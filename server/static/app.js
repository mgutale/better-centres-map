/* ==========================================================================
   Better Leisure Centres Map - Interactive Map Application
   ========================================================================== */

class CentresMap {
    constructor() {
        this.map = null;
        this.markerClusterGroup = null;
        this.centreMarkers = [];
        this.centres = [];
        this.cities = new Set();
        this.currentFilter = {
            query: '',
            city: ''
        };
    }

    /**
     * Initialize the map application
     */
    init() {
        // Initialize Leaflet map centered on UK
        this.map = L.map('map').setView([54, -2], 6);

        // Add CartoDB Positron (light) tiles for clean look
        L.tileLayer('https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png', {
            attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>',
            subdomains: 'abcd',
            maxZoom: 19
        }).addTo(this.map);

        // Initialize marker cluster group
        this.markerClusterGroup = L.markerClusterGroup({
            showCoverageOnHover: true,
            zoomToBoundsOnClick: true,
            spiderfyOnMaxZoom: true,
            removeOutsideVisibleBounds: true,
            animate: true,
            maxClusterRadius: 50,
            disableClusteringAtZoom: 15
        });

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

            // Add unique ID to each centre based on name
            this.centres.forEach((centre, index) => {
                if (!centre.id) {
                    centre.id = `centre-${index}`;
                }
                // Collect unique cities
                if (centre.city) {
                    this.cities.add(centre.city);
                }
            });

            // Update stats display
            this.updateStats();

            // Populate city filter
            this.populateCityFilter();

            if (this.centres.length === 0) {
                console.warn('No centres found');
            }
        } catch (error) {
            console.error('Failed to load centres:', error);
            const centresList = document.getElementById('centres-list');
            if (centresList) {
                centresList.innerHTML = '<div class="error-message">Failed to load centres. Please refresh the page.</div>';
            }
        }
    }

    /**
     * Update the centres count display
     */
    updateStats() {
        const statsText = document.getElementById('centres-count');
        if (statsText) {
            statsText.textContent = `${this.centres.length} centres across ${this.cities.size} locations`;
        }
    }

    /**
     * Populate the city filter dropdown
     */
    populateCityFilter() {
        const cityFilter = document.getElementById('city-filter');
        if (!cityFilter) return;

        // Clear existing options (keep the "All Cities" option)
        cityFilter.innerHTML = '<option value="">All Cities</option>';

        // Add city options sorted alphabetically
        const sortedCities = Array.from(this.cities).sort();
        for (const city of sortedCities) {
            const option = document.createElement('option');
            option.value = city;
            option.textContent = city;
            cityFilter.appendChild(option);
        }
    }

    /**
     * Render centres on map and in sidebar
     */
    renderCentres() {
        // Clear existing markers
        this.clearMarkers();

        const centresList = document.getElementById('centres-list');
        if (centresList) {
            centresList.innerHTML = '';
        }

        // Add marker cluster group to map
        this.map.addLayer(this.markerClusterGroup);

        // Render each centre
        this.centres.forEach(centre => {
            if (centre.latitude && centre.longitude) {
                const markerRef = this.addMarker(centre);
                this.addListItem(centre, markerRef);
            }
        });

        // Show empty state if no centres
        if (this.centres.length === 0 && centresList) {
            centresList.innerHTML = '<div class="empty-state">No centres found</div>';
        }
    }

    /**
     * Get currently filtered centres based on active filters
     */
    getFilteredCentres() {
        const { query, city } = this.currentFilter;

        if (!query && !city) {
            return this.centres;
        }

        return this.centres.filter(centre => {
            // Check city filter
            const cityMatch = !city || (centre.city && centre.city.toLowerCase() === city.toLowerCase());
            if (!cityMatch) return false;

            // If no search query, city match is enough
            if (!query) return true;

            // Check text search
            const name = (centre.name || '').toLowerCase();
            const address = (centre.address || '').toLowerCase();
            const postcode = (centre.postcode || '').toLowerCase();

            return name.includes(query) ||
                   address.includes(query) ||
                   postcode.includes(query);
        });
    }

    /**
     * Clear all existing markers from the map
     */
    clearMarkers() {
        if (this.markerClusterGroup) {
            this.markerClusterGroup.clearLayers();
        }
        this.centreMarkers = [];
    }

    /**
     * Create a custom green marker icon (brand color)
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

        const marker = L.marker([centre.latitude, centre.longitude], { icon: icon });

        // Create popup content
        const popupContent = this.createPopupContent(centre);
        marker.bindPopup(popupContent);

        // Add to cluster group
        this.markerClusterGroup.addLayer(marker);

        // Store marker reference
        const markerRef = {
            centreId: centre.id,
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

        if (centre.city) {
            html += `<p class="popup-city">${this.escapeHtml(centre.city)}</p>`;
        }

        if (centre.address) {
            // Truncate long addresses
            const address = centre.address.length > 60
                ? centre.address.substring(0, 60) + '...'
                : centre.address;
            html += `<p>${this.escapeHtml(address)}</p>`;
        }

        if (centre.postcode) {
            html += `<p><strong>Postcode:</strong> ${this.escapeHtml(centre.postcode)}</p>`;
        }

        if (centre.facilities && centre.facilities.length > 0) {
            html += '<p><strong>Facilities:</strong><br>';
            html += this.escapeHtml(centre.facilities.slice(0, 5).join(', '));
            if (centre.facilities.length > 5) {
                html += ` (+${centre.facilities.length - 5} more)`;
            }
            html += '</p>';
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
        item.dataset.centreId = centre.id;

        let html = `<h3>${this.escapeHtml(centre.name || 'Unknown Centre')}</h3>`;

        if (centre.city) {
            html += `<p class="centre-city">${this.escapeHtml(centre.city)}</p>`;
        }

        if (centre.address) {
            // Truncate long addresses
            const address = centre.address.length > 60
                ? centre.address.substring(0, 60) + '...'
                : centre.address;
            html += `<p class="centre-address">${this.escapeHtml(address)}</p>`;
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

        // Zoom in close to show the centre clearly
        this.map.flyTo([centre.latitude, centre.longitude], 15, {
            duration: 1.2
        });

        // Open popup after animation
        setTimeout(() => {
            if (markerRef && markerRef.marker) {
                markerRef.marker.openPopup();
            }
        }, 1200);
    }

    /**
     * Set active state on a sidebar item
     */
    setActiveItem(activeItem) {
        document.querySelectorAll('.centre-item').forEach(item => {
            item.classList.remove('active');
        });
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
                this.filterCentres(e.target.value, this.currentFilter.city);
            });
        }

        // City filter
        const cityFilter = document.getElementById('city-filter');
        if (cityFilter) {
            cityFilter.addEventListener('change', (e) => {
                this.filterCentres(this.currentFilter.query, e.target.value);
            });
        }

        // Export CSV button
        const exportBtn = document.getElementById('export-btn');
        if (exportBtn) {
            exportBtn.addEventListener('click', () => {
                this.exportToCSV();
            });
        }

        // Mobile menu toggle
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
     * Export centres data to CSV file
     */
    exportToCSV() {
        if (!this.centres || this.centres.length === 0) {
            alert('No centres to export');
            return;
        }

        // Define CSV headers
        const headers = ['Name', 'City', 'Region', 'Address', 'Postcode', 'Phone', 'Latitude', 'Longitude', 'Facilities', 'URL'];

        // Build CSV rows
        const rows = this.centres.map(centre => {
            const facilities = centre.facilities && Array.isArray(centre.facilities)
                ? centre.facilities.join('; ')
                : '';

            return [
                this.escapeCsvField(centre.name || ''),
                this.escapeCsvField(centre.city || ''),
                this.escapeCsvField(centre.region || ''),
                this.escapeCsvField(centre.address || ''),
                this.escapeCsvField(centre.postcode || ''),
                this.escapeCsvField(centre.phone || ''),
                centre.latitude || '',
                centre.longitude || '',
                this.escapeCsvField(facilities),
                centre.url || ''
            ].join(',');
        });

        // Combine headers and rows
        const csvContent = [headers.join(','), ...rows].join('\n');

        // Create and download file
        const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
        const link = document.createElement('a');
        const url = URL.createObjectURL(blob);

        link.setAttribute('href', url);
        link.setAttribute('download', `better-centres-${new Date().toISOString().split('T')[0]}.csv`);
        link.style.visibility = 'hidden';

        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
    }

    /**
     * Escape a field for CSV output
     */
    escapeCsvField(field) {
        if (!field) return '';
        const str = String(field);
        if (str.includes(',') || str.includes('"') || str.includes('\n') || str.includes('\r')) {
            return '"' + str.replace(/"/g, '""') + '"';
        }
        return str;
    }

    /**
     * Filter centres by search query and city
     */
    filterCentres(query, city = '') {
        this.currentFilter.query = query.toLowerCase().trim();
        this.currentFilter.city = city;

        const normalizedQuery = this.currentFilter.query;
        const normalizedCity = this.currentFilter.city.toLowerCase().trim();

        // If no filters applied, show all centres
        if (!normalizedQuery && !normalizedCity) {
            this.renderCentres();
            return;
        }

        const filtered = this.centres.filter(centre => {
            // Check city filter
            const cityMatch = !normalizedCity ||
                (centre.city && centre.city.toLowerCase() === normalizedCity);

            if (!cityMatch) return false;

            // If no search query, city match is enough
            if (!normalizedQuery) return true;

            // Check text search
            const name = (centre.name || '').toLowerCase();
            const address = (centre.address || '').toLowerCase();
            const postcode = (centre.postcode || '').toLowerCase();

            return name.includes(normalizedQuery) ||
                   address.includes(normalizedQuery) ||
                   postcode.includes(normalizedQuery);
        });

        this.renderFilteredCentres(filtered);

        const centresList = document.getElementById('centres-list');
        if (centresList && filtered.length === 0) {
            centresList.innerHTML = '<div class="empty-state">No centres match your search</div>';
        }
    }

    /**
     * Render filtered centres without modifying the full list
     */
    renderFilteredCentres(filteredCentres) {
        // Clear existing markers
        this.clearMarkers();

        const centresList = document.getElementById('centres-list');
        if (centresList) {
            centresList.innerHTML = '';
        }

        // Add marker cluster group to map
        this.map.addLayer(this.markerClusterGroup);

        // Render each filtered centre
        filteredCentres.forEach(centre => {
            if (centre.latitude && centre.longitude) {
                const markerRef = this.addMarker(centre);
                this.addListItem(centre, markerRef);
            }
        });

        // Show empty state if no centres
        if (filteredCentres.length === 0 && centresList) {
            centresList.innerHTML = '<div class="empty-state">No centres found</div>';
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
