/* ==========================================================================
   Better Leisure Centres Map - Interactive Map Application
   ========================================================================== */

class CentresMap {
    constructor() {
        this.map = null;
        this.centreMarkers = [];
        this.centres = [];
    }

    /**
     * Initialize the map application
     */
    init() {
        // Initialize Leaflet map centered on UK
        this.map = L.map('map').setView([54, -2], 6);

        // Add CartoDB Dark Matter tiles for dark theme
        L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
            attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>',
            subdomains: 'abcd',
            maxZoom: 19
        }).addTo(this.map);

        // Load centres and render
        this.loadCentres().then(() => {
            this.renderCentres();
        });

        // Setup event listeners
        this.setupEventListeners();
    }

    /**
     * Fetch centres from the API endpoint
     */
    async loadCentres() {
        try {
            const response = await fetch('/centres');
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            const data = await response.json();
            this.centres = Array.isArray(data) ? data : [];
            if (this.centres.length === 0) {
                console.warn('No centres found');
            }
        } catch (error) {
            console.error('Failed to load centres:', error);
            // Display error message to user
            const centresList = document.getElementById('centres-list');
            if (centresList) {
                centresList.innerHTML = '<div class="error-message">Failed to load centres. Please refresh the page.</div>';
            }
        }
    }

    /**
     * Render centres on map and in sidebar
     */
    renderCentres() {
        // Clear existing markers and list
        this.clearMarkers();

        const centresList = document.getElementById('centres-list');
        if (centresList) {
            centresList.innerHTML = '';
        }

        // Render each centre
        this.centres.forEach(centre => {
            if (centre.latitude && centre.longitude) {
                const marker = this.addMarker(centre);
                this.addListItem(centre, marker);
            }
        });

        // Show empty state if no centres
        if (this.centres.length === 0 && centresList) {
            centresList.innerHTML = '<div class="empty-state">No centres found</div>';
        }
    }

    /**
     * Clear all existing markers from the map
     */
    clearMarkers() {
        this.centreMarkers.forEach(marker => {
            if (marker.marker) {
                this.map.removeLayer(marker.marker);
            }
        });
        this.centreMarkers = [];
    }

    /**
     * Create a custom lime-colored marker icon
     */
    createCustomIcon() {
        return L.divIcon({
            className: 'custom-marker-icon',
            html: '<div class="custom-marker"></div>',
            iconSize: [32, 32],
            iconAnchor: [16, 16],
            popupAnchor: [0, -16]
        });
    }

    /**
     * Add a marker to the map for a centre
     */
    addMarker(centre) {
        const icon = this.createCustomIcon();

        const marker = L.marker([centre.latitude, centre.longitude], { icon: icon })
            .addTo(this.map);

        // Create popup content
        const popupContent = this.createPopupContent(centre);
        marker.bindPopup(popupContent);

        // Store marker reference
        const markerRef = {
            centreId: centre.id || centre.name,
            marker: marker,
            centre: centre
        };
        this.centreMarkers.push(markerRef);

        return markerRef;
    }

    /**
     * Create popup HTML content for a centre
     */
    createPopupContent(centre) {
        let html = `<h3>${this.escapeHtml(centre.name || 'Unknown Centre')}</h3>`;

        if (centre.address) {
            html += `<p>${this.escapeHtml(centre.address)}</p>`;
        }

        if (centre.postcode) {
            html += `<p>Postcode: ${this.escapeHtml(centre.postcode)}</p>`;
        }

        if (centre.facilities && centre.facilities.length > 0) {
            html += '<p><strong>Facilities:</strong></p>';
            html += '<p>' + this.escapeHtml(centre.facilities.join(', ')) + '</p>';
        }

        return html;
    }

    /**
     * Add a centre item to the sidebar list
     */
    addListItem(centre, markerRef) {
        const centresList = document.getElementById('centres-list');
        if (!centresList) return;

        const item = document.createElement('div');
        item.className = 'centre-item';
        item.dataset.centreId = centre.id || centre.name;

        let html = `<h3>${this.escapeHtml(centre.name || 'Unknown Centre')}</h3>`;

        if (centre.address) {
            html += `<p>${this.escapeHtml(centre.address)}</p>`;
        }

        item.innerHTML = html;

        // Click handler - focus on centre
        item.addEventListener('click', () => {
            this.focusCentre(centre, markerRef);
            this.setActiveItem(item);
        });

        centresList.appendChild(item);
    }

    /**
     * Focus map on a centre and open its popup
     */
    focusCentre(centre, markerRef) {
        if (!centre.latitude || !centre.longitude) return;

        // Pan to centre with zoom
        this.map.flyTo([centre.latitude, centre.longitude], 12, {
            duration: 1.5
        });

        // Open popup after animation
        setTimeout(() => {
            if (markerRef && markerRef.marker) {
                markerRef.marker.openPopup();
            }
        }, 1500);
    }

    /**
     * Set active state on a sidebar item
     */
    setActiveItem(activeItem) {
        // Remove active class from all items
        document.querySelectorAll('.centre-item').forEach(item => {
            item.classList.remove('active');
        });

        // Add active class to clicked item
        activeItem.classList.add('active');
    }

    /**
     * Setup event listeners for search and interactions
     */
    setupEventListeners() {
        // Search input
        const searchInput = document.getElementById('search-input');
        if (searchInput) {
            searchInput.addEventListener('input', (e) => {
                this.filterCentres(e.target.value);
            });
        }

        // Mobile menu toggle (if exists)
        const menuToggle = document.querySelector('.menu-toggle');
        const sidebar = document.querySelector('.sidebar');

        if (menuToggle && sidebar) {
            menuToggle.addEventListener('click', () => {
                sidebar.classList.toggle('open');
            });
        }

        // Close sidebar when clicking on map (mobile)
        this.map.on('click', () => {
            if (window.innerWidth <= 768 && sidebar) {
                sidebar.classList.remove('open');
            }
        });
    }

    /**
     * Filter centres by search query
     */
    filterCentres(query) {
        const normalizedQuery = query.toLowerCase().trim();

        if (!normalizedQuery) {
            // Show all centres
            this.renderCentres();
            return;
        }

        // Filter centres
        const filtered = this.centres.filter(centre => {
            const name = (centre.name || '').toLowerCase();
            const address = (centre.address || '').toLowerCase();
            const postcode = (centre.postcode || '').toLowerCase();

            return name.includes(normalizedQuery) ||
                   address.includes(normalizedQuery) ||
                   postcode.includes(normalizedQuery);
        });

        // Temporarily store all centres and render filtered
        const allCentres = this.centres;
        this.centres = filtered;
        this.renderCentres();
        this.centres = allCentres;

        // Update empty state
        const centresList = document.getElementById('centres-list');
        if (centresList && filtered.length === 0) {
            centresList.innerHTML = '<div class="empty-state">No centres match your search</div>';
        }
    }

    /**
     * Escape HTML to prevent XSS
     */
    escapeHtml(text) {
        if (!text) return '';
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
}

// Initialize on DOM ready
document.addEventListener('DOMContentLoaded', () => {
    const app = new CentresMap();
    app.init();
});
