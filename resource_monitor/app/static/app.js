class ResourceMonitorApp {
    constructor() {
        this.app = document.getElementById('app');
        this.currentUser = null;
        this.eventSource = null;
        this.init();
    }

    async init() {
        try {
            const response = await fetch('/auth/me');
            if (response.ok) {
                this.currentUser = await response.json();
                this.renderIncidents();
            } else {
                this.renderLogin();
            }
        } catch (error) {
            this.renderLogin();
        }
    }

    renderLogin() {
        this.app.innerHTML = `
            <div class="login-container">
                <h1>Resource Monitor</h1>
                <form id="login-form">
                    <input type="email" id="email" placeholder="Email" required />
                    <input type="password" id="password" placeholder="Password" required />
                    <button type="submit">Sign in</button>
                </form>
                <div id="error" class="error hidden"></div>
            </div>
        `;

        document.getElementById('login-form').addEventListener('submit', (e) => {
            e.preventDefault();
            this.handleLogin();
        });
    }

    async handleLogin() {
        const email = document.getElementById('email').value;
        const password = document.getElementById('password').value;
        const errorDiv = document.getElementById('error');

        try {
            const response = await fetch('/auth/login', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ email, password })
            });

            if (response.ok) {
                const data = await response.json();
                this.currentUser = data;
                this.renderIncidents();
            } else {
                const error = await response.json();
                errorDiv.textContent = error.error || 'Login failed';
                errorDiv.classList.remove('hidden');
            }
        } catch (error) {
            errorDiv.textContent = 'Network error';
            errorDiv.classList.remove('hidden');
        }
    }

    renderIncidents() {
        this.app.innerHTML = `
            <header>
                <h1>Incidents</h1>
                <div>
                    <span>Welcome, ${this.currentUser.email}</span>
                    <button id="logout">Logout</button>
                </div>
            </header>
            <table>
                <thead>
                    <tr>
                        <th>ID</th>
                        <th>Machine</th>
                        <th>Type</th>
                        <th>Status</th>
                        <th>Start</th>
                        <th>End</th>
                        <th>Details</th>
                    </tr>
                </thead>
                <tbody id="incidents-table"></tbody>
            </table>
        `;

        document.getElementById('logout').addEventListener('click', () => {
            this.handleLogout();
        });

        this.loadIncidents();
        this.connectSSE();
    }

    async loadIncidents() {
        try {
            const response = await fetch('/api/incidents');
            if (!response.ok) {
                this.renderLogin();
                return;
            }
            const data = await response.json();
            this.renderIncidentsTable(data.incidents || []);
        } catch (error) {
            console.error('Failed to load incidents:', error);
        }
    }

    renderIncidentsTable(incidents) {
        const tbody = document.getElementById('incidents-table');
        tbody.innerHTML = '';
        incidents.forEach(incident => this.addIncidentRow(incident));
    }

    addIncidentRow(incident) {
        const tbody = document.getElementById('incidents-table');
        const tr = document.createElement('tr');
        tr.id = `incident-${incident.id}`;
        tr.innerHTML = `
            <td>${incident.id}</td>
            <td>${incident.machine}</td>
            <td>${incident.type}</td>
            <td><span class="badge ${incident.is_active ? 'active' : 'closed'}">${incident.is_active ? 'active' : 'closed'}</span></td>
            <td>${incident.start_time || ''}</td>
            <td>${incident.end_time || ''}</td>
            <td><pre style="margin:0">${incident.details ? JSON.stringify(incident.details, null, 0) : ''}</pre></td>
        `;
        tbody.insertBefore(tr, tbody.firstChild);
    }

    connectSSE() {
        if (this.eventSource) {
            this.eventSource.close();
        }

        this.eventSource = new EventSource('/events/incidents');
        this.eventSource.addEventListener('incident', (event) => {
            try {
                const incident = JSON.parse(event.data);
                this.addIncidentRow(incident);
            } catch (error) {
                console.error('Failed to parse incident:', error);
            }
        });

        this.eventSource.onerror = () => {
            this.eventSource.close();
            setTimeout(() => this.connectSSE(), 2000);
        };
    }

    async handleLogout() {
        try {
            await fetch('/auth/logout');
            this.currentUser = null;
            if (this.eventSource) {
                this.eventSource.close();
                this.eventSource = null;
            }
            this.renderLogin();
        } catch (error) {
            console.error('Logout failed:', error);
        }
    }
}

document.addEventListener('DOMContentLoaded', () => {
    new ResourceMonitorApp();
});
