/**
 * Simulacra Rancher - Web Client
 * Responsive JavaScript for mobile and desktop
 */

// API Base URL - auto-detect based on current host
const API_BASE = `${window.location.protocol}//${window.location.host}/api`;

// Game state
let gameState = {
    stats: {},
    buildings: {},
    drones: []
};

// UI Elements
const elements = {
    cycles: document.getElementById('cycles'),
    bitcoins: document.getElementById('bitcoins'),
    silicon: document.getElementById('silicon'),
    drones: document.getElementById('drones'),
    hatchBtn: document.getElementById('hatchBtn'),
    saveBtn: document.getElementById('saveBtn'),
    hatchCost: document.getElementById('hatchCost'),
    eventLog: document.getElementById('eventLog'),
    statusMessage: document.getElementById('statusMessage'),
    leftPanel: document.getElementById('leftPanel')
};

// Building categories
const BUILDING_CATEGORIES = {
    basic: ['farm', 'mine', 'sawmill'],
    advanced: ['warehouse', 'smelter', 'lab'],
    expert: ['training_ground', 'hospital', 'road']
};

// Initialize
document.addEventListener('DOMContentLoaded', async () => {
    console.log('Simulacra Rancher - Web Client Initialized');
    
    const loadingScreen = document.getElementById('loadingScreen');
    const mainContainer = document.getElementById('mainContainer');
    const loadingSubtext = document.getElementById('loadingSubtext');
    
    try {
        // Show loading screen
        if (loadingScreen) loadingScreen.classList.add('active');
        if (mainContainer) mainContainer.style.display = 'none';
        
        // Update loading text
        if (loadingSubtext) loadingSubtext.textContent = 'Setting up event listeners...';
        await new Promise(resolve => setTimeout(resolve, 100));
        
        // Setup event listeners
        setupEventListeners();
        setupJobModal();
        
        if (loadingSubtext) loadingSubtext.textContent = 'Loading game state...';
        await new Promise(resolve => setTimeout(resolve, 100));
        
        // Load initial data
        await loadGameState();
        
        if (loadingSubtext) loadingSubtext.textContent = 'Loading buildings...';
        await new Promise(resolve => setTimeout(resolve, 100));
        
        await loadBuildings();
        
        if (loadingSubtext) loadingSubtext.textContent = 'Initializing clock...';
        await new Promise(resolve => setTimeout(resolve, 100));
        
        updateClock();
        
        if (loadingSubtext) loadingSubtext.textContent = 'Starting update loop...';
        await new Promise(resolve => setTimeout(resolve, 200));
        
        // Start update loop
        setInterval(updateGame, 1000); // Update every second
        
        // Hide loading screen and show main container
        if (loadingSubtext) loadingSubtext.textContent = 'Ready!';
        await new Promise(resolve => setTimeout(resolve, 300));
        
        if (loadingScreen) loadingScreen.classList.remove('active');
        if (mainContainer) {
            mainContainer.style.display = 'flex';
            // Force bottom-nav to be visible
            const bottomNav = document.querySelector('.bottom-nav');
            if (bottomNav) {
                bottomNav.style.display = 'flex';
                bottomNav.style.visibility = 'visible';
                bottomNav.style.opacity = '1';
                bottomNav.style.position = 'relative';
                bottomNav.style.height = 'auto';
                bottomNav.style.minHeight = '50px';
                bottomNav.style.width = '100%';
                bottomNav.style.zIndex = '1000';
                // Make sure it's not hidden
                bottomNav.style.overflow = 'visible';
                // Force it to the bottom
                bottomNav.style.marginTop = 'auto';
            }
            // Also ensure container shows everything
            mainContainer.style.overflowY = 'auto';
            mainContainer.style.overflowX = 'hidden';
        }
        
    } catch (error) {
        console.error('Initialization error:', error);
        if (loadingSubtext) loadingSubtext.textContent = 'Error loading game. Please refresh.';
        if (loadingScreen) loadingScreen.classList.add('error');
    }
});

function setupEventListeners() {
    // Hatch button
    elements.hatchBtn.addEventListener('click', async () => {
        try {
            const response = await fetch(`${API_BASE}/game/actions/hatch`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' }
            });
            const data = await response.json();
            
            if (data.success) {
                showStatus(`Opened loot box: ${data.drone.name} (${data.drone.rarity.toUpperCase()})`, 'success');
                loadGameState();
                loadBuildings();
            } else {
                showStatus(data.error, 'error');
            }
        } catch (error) {
            showStatus('Failed to open loot box', 'error');
            console.error('Hatch error:', error);
        }
    });
    
    // Save button
    elements.saveBtn.addEventListener('click', async () => {
        try {
            const response = await fetch(`${API_BASE}/game/actions/save`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' }
            });
            const data = await response.json();
            
            if (data.success) {
                showStatus('Game saved!', 'success');
            }
        } catch (error) {
            showStatus('Failed to save game', 'error');
            console.error('Save error:', error);
        }
    });
    
    // Assign Jobs button
    const assignJobsBtn = document.getElementById('assignJobsBtn');
    if (assignJobsBtn) {
        assignJobsBtn.addEventListener('click', () => {
            const modal = document.getElementById('jobModal');
            if (modal) {
                modal.classList.add('active');
                loadCurrentJobAssignments();
            }
        });
    }
    
    // Auto Assign button
    const autoAssignBtn = document.getElementById('autoAssignBtn');
    if (autoAssignBtn) {
        autoAssignBtn.addEventListener('click', async () => {
            try {
                const response = await fetch(`${API_BASE}/game/actions/auto-assign`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' }
                });
                const data = await response.json();
                
                if (data.success) {
                    showStatus('Drones auto-assigned to optimal jobs!', 'success');
                    loadGameState();
                    loadDrones();
                } else {
                    showStatus(data.error || 'Failed to auto-assign jobs', 'error');
                }
            } catch (error) {
                showStatus('Failed to auto-assign jobs', 'error');
                console.error('Auto-assign error:', error);
            }
        });
    }
    
    // Navigation buttons
    document.querySelectorAll('.nav-btn').forEach(btn => {
        btn.addEventListener('click', (e) => {
            const view = e.target.dataset.view;
            switchView(view);
        });
    });
}

async function loadGameState() {
    try {
        // Add cache-busting timestamp
        const timestamp = new Date().getTime();
        const response = await fetch(`${API_BASE}/game/state?t=${timestamp}`, {
            cache: 'no-store',
            headers: {
                'Cache-Control': 'no-cache',
                'Pragma': 'no-cache'
            }
        });
        const data = await response.json();
        
        if (data.success) {
            gameState.stats = data.stats;
            updateUI();
        }
    } catch (error) {
        console.error('Failed to load game state:', error);
        throw error;
    }
}

async function loadBuildings() {
    try {
        // Add cache-busting timestamp
        const timestamp = new Date().getTime();
        const response = await fetch(`${API_BASE}/game/buildings?t=${timestamp}`, {
            cache: 'no-store',
            headers: {
                'Cache-Control': 'no-cache',
                'Pragma': 'no-cache'
            }
        });
        const data = await response.json();
        
        if (data.success) {
            gameState.buildings = data.buildings;
            renderBuildings();
        }
    } catch (error) {
        console.error('Failed to load buildings:', error);
        throw error;
    }
}

function updateUI() {
    const stats = gameState.stats;
    
    // Update resources
    elements.cycles.textContent = `${(stats.cycles || 0).toFixed(1)}/${(stats.cycle_cap || 0).toFixed(1)}`;
    elements.bitcoins.textContent = (stats.bitcoins || 0).toFixed(1);
    elements.silicon.textContent = (stats.silicon || 0).toFixed(1);
    elements.drones.textContent = `${stats.alive_drones || 0}/${stats.total_drones || 0}`;
    
    // Update supply
    const supplyEl = document.getElementById('supply');
    if (supplyEl && stats.supply_used !== undefined && stats.supply_cap !== undefined) {
        supplyEl.textContent = `${stats.supply_used}/${stats.supply_cap}`;
        // Color code: red if near cap
        if (stats.supply_used >= stats.supply_cap) {
            supplyEl.style.color = 'var(--danger)';
        } else if (stats.supply_used >= stats.supply_cap * 0.9) {
            supplyEl.style.color = 'var(--warning)';
        } else {
            supplyEl.style.color = 'var(--text)';
        }
    }
    
    // Update hatch button cost
    const cycles = stats.cycles || 0;
    const lootBoxPool = stats.loot_box_pool || 0;
    const canAfford = cycles >= 100 && lootBoxPool > 0;
    elements.hatchCost.textContent = `Cost: 100 cycles (${lootBoxPool} boxes available)`;
    elements.hatchCost.className = 'btn-cost ' + (canAfford ? 'affordable' : 'unaffordable');
    elements.hatchBtn.disabled = !canAfford;
    
    // Update overview stats
    updateOverviewStats();
}

function renderBuildings() {
    // Buildings are now only in the Buildings view, not overview
    // This function is kept for the Buildings view
}

function updateOverviewStats() {
    const statsEl = document.getElementById('overviewStats');
    if (!statsEl || !gameState.stats) return;
    
    const stats = gameState.stats;
    const buildings = gameState.buildings || {};
    
    // Count total buildings
    let totalBuildings = 0;
    Object.values(buildings).forEach(b => {
        totalBuildings += (b.count || 0);
    });
    
    statsEl.innerHTML = `
        <div class="stat-item">
            <span class="stat-label">Total Buildings:</span>
            <span class="stat-value">${totalBuildings}</span>
        </div>
        <div class="stat-item">
            <span class="stat-label">Alive Drones:</span>
            <span class="stat-value">${stats.alive_drones || 0}</span>
        </div>
        <div class="stat-item">
            <span class="stat-label">Total Drones Created:</span>
            <span class="stat-value">${stats.total_drones || 0}</span>
        </div>
        <div class="stat-item">
            <span class="stat-label">Cycle Cap:</span>
            <span class="stat-value">${(stats.cycle_cap || 0).toFixed(0)}</span>
        </div>
        <div class="stat-item">
            <span class="stat-label">Loot Box Pool:</span>
            <span class="stat-value">${stats.loot_box_pool || 0}</span>
        </div>
    `;
}

function createBuildingButton(buildingType, tier) {
    const building = gameState.buildings[buildingType];
    if (!building) return document.createElement('div');
    
    const cycles = gameState.stats.cycles || 0;
    const canAfford = cycles >= building.cost;
    
    const btn = document.createElement('button');
    btn.className = 'building-btn';
    btn.dataset.buildingType = buildingType;
    btn.dataset.tier = tier;
    
    // Building name (capitalize)
    const name = buildingType.split('_').map(w => 
        w.charAt(0).toUpperCase() + w.slice(1)
    ).join(' ');
    
    btn.innerHTML = `
        <span class="btn-text">${name}</span>
        <span class="btn-cost ${canAfford ? 'affordable' : 'unaffordable'}">Cost: ${building.cost}</span>
        <span class="btn-count tier-${tier}">Owned: ${building.count}</span>
    `;
    
    // Tooltip
    btn.dataset.tooltip = `${name} (${tier.toUpperCase()} Tier)\nCost: ${building.cost} cycles\nOwned: ${building.count}`;
    
    // Click handler
    btn.addEventListener('click', async () => {
        try {
            const response = await fetch(`${API_BASE}/game/buildings/${buildingType}`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' }
            });
            const data = await response.json();
            
            if (data.success) {
                showStatus(`${name} purchased!`, 'success');
                loadGameState();
                loadBuildings();
            } else {
                showStatus(data.error, 'error');
            }
        } catch (error) {
            showStatus(`Failed to purchase ${name}`, 'error');
            console.error('Purchase error:', error);
        }
    });
    
    return btn;
}

function switchView(view) {
    // Update nav buttons
    document.querySelectorAll('.nav-btn').forEach(btn => {
        btn.classList.remove('active');
        if (btn.dataset.view === view) {
            btn.classList.add('active');
        }
    });
    
    // Hide all view panels
    document.querySelectorAll('.view-panel').forEach(panel => {
        panel.classList.remove('active');
    });
    
    // Show selected view
    const viewPanel = document.getElementById(`${view}View`);
    if (viewPanel) {
        viewPanel.classList.add('active');
        
        // Load view-specific data
        if (view === 'overview') {
            // Update overview stats when viewing overview
            updateOverviewStats();
        } else if (view === 'drones') {
            loadDrones();
        } else if (view === 'buildings') {
            loadBuildingsView();
        } else if (view === 'research') {
            loadResearch();
        } else if (view === 'status') {
            loadStatus();
        } else if (view === 'uniques') {
            loadUniques();
        } else if (view === 'settings') {
            loadSettings();
        } else if (view === 'crafting') {
            loadCrafting();
        } else if (view === 'capture') {
            loadCapture();
        }
    }
}

function showStatus(message, type = 'success') {
    elements.statusMessage.textContent = message;
    elements.statusMessage.className = `status-message ${type} show`;
    
    setTimeout(() => {
        elements.statusMessage.classList.remove('show');
    }, 3000);
}

async function loadEvents() {
    try {
        const response = await fetch(`${API_BASE}/game/events`);
        const data = await response.json();
        
        if (data.success && data.events) {
            renderEvents(data.events);
        }
    } catch (error) {
        console.error('Failed to load events:', error);
    }
}

function renderEvents(events) {
    const logContent = elements.eventLog;
    logContent.innerHTML = '';
    
    if (events.length === 0) {
        logContent.innerHTML = '<div class="log-entry">No events yet...</div>';
        return;
    }
    
    // Show last 50 events (most recent first)
    const recentEvents = events.slice(-50).reverse();
    
    recentEvents.forEach(event => {
        const entry = document.createElement('div');
        entry.className = 'log-entry';
        
        // Determine event type for color
        if (event.includes('[+]') || event.includes('GOOD EVENT')) {
            entry.className += ' good';
        } else if (event.includes('[-]') || event.includes('BAD EVENT') || event.includes('SYSTEM FAILURE')) {
            entry.className += ' bad';
        } else if (event.includes('[~]') || event.includes('NEUTRAL')) {
            entry.className += ' neutral';
        } else if (event.includes('[RAID]') || event.includes('[COMBAT]')) {
            entry.className += ' combat';
        } else if (event.includes('[TRAINING]') && event.includes('gained')) {
            entry.className += ' training';
        } else if (event.includes('[PULSE]')) {
            entry.className += ' pulse';
        }
        
        entry.textContent = event;
        logContent.appendChild(entry);
    });
    
    // Auto-scroll to bottom
    logContent.scrollTop = logContent.scrollHeight;
}

// updateGame is defined later after all functions are loaded

function updateClock() {
    const stats = gameState.stats;
    if (!stats) return;
    
    // Format game time (seconds to hours:minutes)
    const totalSeconds = stats.time_played || 0;
    const hours = Math.floor(totalSeconds / 3600);
    const minutes = Math.floor((totalSeconds % 3600) / 60);
    const timeStr = `${String(hours).padStart(2, '0')}:${String(minutes).padStart(2, '0')}`;
    
    document.getElementById('clockTime').textContent = timeStr;
    
    // Update pulse phase
    const pulsePhase = stats.pulse_phase || 0;
    const pulseYear = stats.pulse_year || 0;
    document.getElementById('clockPhase').textContent = `P${pulsePhase} Y${pulseYear}`;
}

async function loadDrones() {
    try {
        const response = await fetch(`${API_BASE}/game/drones`);
        const data = await response.json();
        
        if (data.success) {
            gameState.drones = data.drones;
            renderDronesTable(data.drones);
            updateDronesViewStats(data.drones);
        }
    } catch (error) {
        console.error('Failed to load drones:', error);
    }
}

function renderDronesTable(drones) {
    const tbody = document.getElementById('dronesTableBody');
    tbody.innerHTML = '';
    
    if (drones.length === 0) {
        tbody.innerHTML = '<tr><td colspan="11" class="empty-state">No drones yet. Hatch a loot box to get started!</td></tr>';
        return;
    }
    
    drones.forEach(drone => {
        const row = document.createElement('tr');
        
        // Mobile data-labels for responsive table
        row.innerHTML = `
            <td data-label="Name"><span class="rarity-${drone.rarity}">${drone.name}</span></td>
            <td data-label="Rarity"><span class="rarity-${drone.rarity}">${drone.rarity.toUpperCase()}</span></td>
            <td data-label="Job">${drone.job || 'IDLE'}</td>
            <td data-label="HP">${drone.hp}/${drone.max_hp}</td>
            <td data-label="STR">${drone.stats.str}</td>
            <td data-label="DEX">${drone.stats.dex}</td>
            <td data-label="CON">${drone.stats.con}</td>
            <td data-label="INT">${drone.stats.int}</td>
            <td data-label="WIS">${drone.stats.wis}</td>
            <td data-label="CHA">${drone.stats.cha}</td>
            <td data-label="Actions">
                <button class="btn-small" onclick="showDroneDetails('${drone.id}')">Details</button>
            </td>
        `;
        
        tbody.appendChild(row);
    });
}

function updateDronesViewStats(drones) {
    const stats = gameState.stats;
    const alive = drones.length;
    const total = stats.total_drones || 0;
    document.getElementById('dronesViewStats').textContent = `${alive} alive / ${total} total`;
}

function loadBuildingsView() {
    // Buildings view uses same data as overview
    loadBuildings();
    renderBuildingsView();
}

function renderBuildingsView() {
    const buildings = gameState.buildings;
    if (!buildings) return;
    
    // Clear grids
    document.getElementById('buildingsGridBasic').innerHTML = '';
    document.getElementById('buildingsGridAdvanced').innerHTML = '';
    document.getElementById('buildingsGridExpert').innerHTML = '';
    
    // Count total buildings
    let totalBuildings = 0;
    
    // Render by category
    BUILDING_CATEGORIES.basic.forEach(type => {
        const building = buildings[type];
        if (building) {
            totalBuildings += building.count;
            const card = createBuildingCard(type, building, 'basic');
            document.getElementById('buildingsGridBasic').appendChild(card);
        }
    });
    
    BUILDING_CATEGORIES.advanced.forEach(type => {
        const building = buildings[type];
        if (building) {
            totalBuildings += building.count;
            const card = createBuildingCard(type, building, 'advanced');
            document.getElementById('buildingsGridAdvanced').appendChild(card);
        }
    });
    
    BUILDING_CATEGORIES.expert.forEach(type => {
        const building = buildings[type];
        if (building) {
            totalBuildings += building.count;
            const card = createBuildingCard(type, building, 'expert');
            document.getElementById('buildingsGridExpert').appendChild(card);
        }
    });
    
    // Update stats
    document.getElementById('buildingsViewStats').textContent = `${totalBuildings} total`;
}

function createBuildingCard(buildingType, building, tier) {
    const card = document.createElement('div');
    card.className = 'building-card';
    
    const name = buildingType.split('_').map(w => 
        w.charAt(0).toUpperCase() + w.slice(1)
    ).join(' ');
    
    const stats = gameState.stats || {};
    const cycles = stats.cycles || 0;
    const canAfford = cycles >= building.cost;
    
    card.innerHTML = `
        <div class="building-card-header">
            <span class="building-card-name">${name}</span>
            <span class="building-card-count">${building.count}</span>
        </div>
        <div class="building-card-info">
            ${getBuildingDescription(buildingType)}
        </div>
        <div class="building-card-cost ${canAfford ? 'affordable' : 'unaffordable'}">
            Cost: ${building.cost} cycles
        </div>
        <button class="building-card-btn" data-building-type="${buildingType}" ${!canAfford ? 'disabled' : ''}>
            Purchase
        </button>
    `;
    
    // Add click handler
    const btn = card.querySelector('.building-card-btn');
    btn.addEventListener('click', async () => {
        try {
            const response = await fetch(`${API_BASE}/game/buildings/${buildingType}`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' }
            });
            const data = await response.json();
            
            if (data.success) {
                showStatus(`${name} purchased!`, 'success');
                loadGameState();
                loadBuildings();
                renderBuildingsView();
            } else {
                showStatus(data.error, 'error');
            }
        } catch (error) {
            showStatus(`Failed to purchase ${name}`, 'error');
            console.error('Purchase error:', error);
        }
    });
    
    return card;
}

function getBuildingDescription(buildingType) {
    const descriptions = {
        'farm': 'Increases cycle production',
        'mine': 'Increases bitcoin production',
        'sawmill': 'Increases silicon production',
        'warehouse': 'Increases storage capacity',
        'smelter': 'Improves crafting efficiency',
        'lab': 'Reduces research costs',
        'training_ground': 'Improves training efficiency',
        'hospital': 'Reduces injury chance',
        'road': 'Improves movement speed'
    };
    return descriptions[buildingType] || 'Building';
}

function loadCurrentJobAssignments() {
    const stats = gameState.stats;
    if (!stats) return;
    
    // Update sliders with current job counts
    const jobMap = {
        'jobGathererCycles': stats.gatherer_cycles || 0,
        'jobGathererBitcoins': stats.gatherer_bitcoins || 0,
        'jobGathererSilicon': stats.gatherer_silicon || 0,
        'jobDefenders': stats.defenders || 0,
        'jobResearchers': stats.researchers || 0
    };
    
    Object.entries(jobMap).forEach(([sliderId, value]) => {
        const slider = document.getElementById(sliderId);
        const valueDisplay = document.getElementById(`${sliderId}Value`);
        if (slider && valueDisplay) {
            slider.value = value;
            valueDisplay.textContent = value;
        }
    });
    
    // Update max values based on alive drones
    const maxDrones = stats.alive_drones || 0;
    const sliders = ['jobGathererCycles', 'jobGathererBitcoins', 'jobGathererSilicon', 'jobDefenders', 'jobResearchers'];
    sliders.forEach(sliderId => {
        const slider = document.getElementById(sliderId);
        if (slider) {
            slider.max = maxDrones;
        }
    });
}

// Job Assignment Modal
function setupJobModal() {
    const modal = document.getElementById('jobModal');
    const closeBtn = document.getElementById('jobModalClose');
    const cancelBtn = document.getElementById('jobModalCancel');
    const saveBtn = document.getElementById('jobModalSave');
    
    // Slider handlers
    const sliders = ['jobGathererCycles', 'jobGathererBitcoins', 'jobGathererSilicon', 'jobDefenders', 'jobResearchers', 'jobWeavers', 'jobAlchemists'];
    sliders.forEach(sliderId => {
        const slider = document.getElementById(sliderId);
        if (slider) {
            const valueDisplay = document.getElementById(`${sliderId}Value`);
            if (valueDisplay) {
                slider.addEventListener('input', (e) => {
                    valueDisplay.textContent = e.target.value;
                });
            }
        }
    });
    
    // Close handlers
    [closeBtn, cancelBtn].forEach(btn => {
        btn.addEventListener('click', () => {
            modal.classList.remove('active');
        });
    });
    
    // Save handler
    saveBtn.addEventListener('click', async () => {
        const assignments = {
            gatherer_cycles: parseInt(document.getElementById('jobGathererCycles').value) || 0,
            gatherer_bitcoins: parseInt(document.getElementById('jobGathererBitcoins').value) || 0,
            gatherer_silicon: parseInt(document.getElementById('jobGathererSilicon').value) || 0,
            defenders: parseInt(document.getElementById('jobDefenders').value) || 0,
            researchers: parseInt(document.getElementById('jobResearchers').value) || 0,
            weavers: parseInt(document.getElementById('jobWeavers')?.value || 0) || 0,
            alchemists: parseInt(document.getElementById('jobAlchemists')?.value || 0) || 0
        };
        
        try {
            const response = await fetch(`${API_BASE}/game/actions/assign-jobs`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(assignments)
            });
            const data = await response.json();
            
            if (data.success) {
                showStatus('Jobs assigned successfully!', 'success');
                modal.classList.remove('active');
                loadGameState();
                if (document.getElementById('dronesView').classList.contains('active')) {
                    loadDrones();
                }
            } else {
                showStatus(data.error || 'Failed to assign jobs', 'error');
            }
        } catch (error) {
            showStatus('Failed to assign jobs', 'error');
            console.error('Job assignment error:', error);
        }
    });
    
    // Close on overlay click
    modal.addEventListener('click', (e) => {
        if (e.target === modal) {
            modal.classList.remove('active');
        }
    });
}


// Research Functions
async function loadResearch() {
    try {
        const response = await fetch(`${API_BASE}/game/research`);
        const data = await response.json();
        
        if (data.success) {
            renderResearchView(data);
        }
    } catch (error) {
        console.error('Failed to load research:', error);
    }
}

function renderResearchView(data) {
    const { tech_tree, active_research, stats, discoveries, research_efficiency_level, max_research_slots, salvage_unlocked, salvage_status, research_salvagers_unlocked, auto_gathering_researchers } = data;
    
    // Update stats (Phase B: Include Research Efficiency info)
    const efficiencyInfo = research_efficiency_level > 0 
        ? ` | Efficiency Level: ${research_efficiency_level} (${max_research_slots} slots)`
        : '';
    document.getElementById('researchViewStats').textContent = `${stats.researched}/${stats.total_techs} completed${efficiencyInfo}`;
    
    // Phase B: Show Research Efficiency panel (always show, even if level 0)
    const efficiencyPanel = document.getElementById('researchEfficiencyPanel');
    if (efficiencyPanel) {
        efficiencyPanel.style.display = 'block';
        const levelEl = document.getElementById('researchEfficiencyLevel');
        const slotsEl = document.getElementById('maxResearchSlots');
        if (levelEl) levelEl.textContent = research_efficiency_level || 0;
        if (slotsEl) slotsEl.textContent = max_research_slots || 1;
    }
    
    // Phase C: Show Salvage panel if unlocked
    const salvagePanel = document.getElementById('salvagePanel');
    if (salvagePanel && salvage_unlocked) {
        salvagePanel.style.display = 'block';
        loadSalvageStatus();
    } else if (salvagePanel) {
        salvagePanel.style.display = 'none';
    }
    
    // Render active research
    if (active_research) {
        document.getElementById('activeResearchPanel').style.display = 'block';
        const card = document.getElementById('activeResearchCard');
        const timeRemaining = active_research.time_remaining || 0;
        const hoursRemaining = (timeRemaining / 3600).toFixed(1);
        card.innerHTML = `
            <div class="tech-card-header">
                <span class="tech-card-name">${active_research.tech_name}</span>
                <span class="tech-card-status ${active_research.is_paused ? 'locked' : 'available'}">
                    ${active_research.is_paused ? 'PAUSED' : 'RESEARCHING'}
                </span>
            </div>
            <div class="tech-card-description">
                Researchers: ${active_research.researcher_count} | 
                Cycles: ${active_research.cycles_spent.toFixed(1)}/${active_research.effective_cost.toFixed(1)} |
                Time: ${hoursRemaining}h remaining
            </div>
            <div class="tech-card-progress">
                <div class="progress-bar">
                    <div class="progress-fill" style="width: ${active_research.progress}%"></div>
                </div>
                <div style="margin-top: 4px; font-size: 11px; color: var(--text-dim);">
                    ${active_research.progress.toFixed(1)}% complete
                </div>
            </div>
            <div class="status-actions">
                ${active_research.is_paused ? 
                    `<button class="btn-small" onclick="resumeResearch()">Resume</button>` :
                    `<button class="btn-small" onclick="pauseResearch()">Pause</button>`
                }
                <button class="btn-small" onclick="cancelResearch()">Cancel</button>
            </div>
        `;
    } else {
        document.getElementById('activeResearchPanel').style.display = 'none';
    }
    
    // Render tech tree by category (filter by visibility)
    const categoryMap = {
        'base_stats': 'techGridBaseStats',
        'gathering': 'techGridGathering',
        'combat': 'techGridCombat',
        'hardware': 'techGridHardware',
        'buildings': 'techGridBuildings',
        'automation': 'techGridAutomation',
        'supply': 'techGridSupply'
    };
    
    // Clear all grids
    Object.values(categoryMap).forEach(gridId => {
        const grid = document.getElementById(gridId);
        if (grid) grid.innerHTML = '';
    });
    
    // Group techs by category (only visible techs)
    const techsByCategory = {};
    Object.values(tech_tree).forEach(tech => {
        // Phase A: Only show visible techs (discovery-gated)
        if (!tech.is_visible) return;
        
        const cat = tech.category;
        if (!techsByCategory[cat]) {
            techsByCategory[cat] = [];
        }
        techsByCategory[cat].push(tech);
    });
    
    // Render each category
    Object.entries(techsByCategory).forEach(([category, techs]) => {
        const gridId = categoryMap[category];
        if (!gridId) return;
        
        const grid = document.getElementById(gridId);
        if (!grid) return;
        
        techs.forEach(tech => {
            const card = createTechCard(tech, tech_tree, discoveries);
            grid.appendChild(card);
        });
    });
}

function createTechCard(tech, tech_tree, discoveries = {}) {
    const card = document.createElement('div');
    
    // Check if prerequisites are met
    const prerequisitesMet = tech.prerequisites.every(prereq => 
        tech_tree[prereq] && tech_tree[prereq].researched
    );
    
    let status = 'locked';
    if (tech.researched) {
        status = 'researched';
    } else if (prerequisitesMet) {
        status = 'available';
    }
    
    card.className = `tech-card ${status}`;
    
    // Phase A: Use new fields (base_cycles_cost, base_research_duration)
    const durationHours = (tech.base_research_duration || tech.research_duration || 86400) / 3600;
    const costTotal = tech.base_cycles_cost || (tech.cycles_per_second * tech.research_duration);
    
    // Calculate effective cost/duration with speedup preview
    const speedup = tech.speedup_preview || {time_reduction: 0.0, cost_reduction: 0.0};
    const effectiveCost = costTotal * (1.0 - speedup.cost_reduction);
    const effectiveDuration = durationHours * (1.0 - speedup.time_reduction);
    
    // Phase B: Special handling for Research Efficiency (7-day timer)
    const isResearchEfficiency = tech.id && tech.id.startsWith('research_efficiency_');
    let durationDisplay = '';
    if (isResearchEfficiency) {
        const daysRemaining = (effectiveDuration / 24).toFixed(1);
        durationDisplay = `${daysRemaining} days`;
    } else {
        durationDisplay = `${effectiveDuration.toFixed(1)}h`;
    }
    
    // Build discovery requirements display
    let discoveryText = '';
    if (tech.discovery_requirements && tech.discovery_requirements.length > 0) {
        const reqs = tech.discovery_requirements.map(req => {
            const itemType = req.type;
            const itemId = req.id;
            const isDiscovered = discoveries[itemType + 's']?.includes(itemId) || false;
            return `${itemType}: ${itemId} ${isDiscovered ? '✓' : '✗'}`;
        });
        discoveryText = `<div class="tech-card-cost" style="font-size: 11px; margin-top: 4px; color: var(--text-dim);">
            Discovery: ${reqs.join(', ')}
        </div>`;
    }
    
    // Build sacrificial inputs display
    let sacrificeText = '';
    if (tech.sacrificial_inputs && Object.keys(tech.sacrificial_inputs).length > 0) {
        const sacrifices = Object.entries(tech.sacrificial_inputs).map(([item, qty]) => `${qty}x ${item}`).join(', ');
        sacrificeText = `<div class="tech-card-cost" style="font-size: 11px; margin-top: 4px;">
            Sacrifice: ${sacrifices}
        </div>`;
    }
    
    // Speedup preview
    let speedupText = '';
    if (speedup.time_reduction > 0 || speedup.cost_reduction > 0) {
        speedupText = `<div class="tech-card-cost" style="font-size: 11px; margin-top: 4px; color: var(--accent);">
            Speedup: ${(speedup.time_reduction * 100).toFixed(1)}% time, ${(speedup.cost_reduction * 100).toFixed(1)}% cost
        </div>`;
    }
    
    card.innerHTML = `
        <div class="tech-card-header">
            <span class="tech-card-name">${tech.name}</span>
            <span class="tech-card-status ${status}">${status.toUpperCase()}</span>
        </div>
        <div class="tech-card-description">${tech.description}</div>
        <div class="tech-card-cost">
            Cost: ${effectiveCost.toFixed(0)} cycles | 
            Duration: ${durationDisplay}
        </div>
        ${discoveryText}
        ${sacrificeText}
        ${speedupText}
        ${tech.prerequisites.length > 0 ? `
            <div class="tech-card-cost" style="font-size: 11px; margin-top: 4px;">
                Requires: ${tech.prerequisites.map(p => tech_tree[p]?.name || p).join(', ')}
            </div>
        ` : ''}
    `;
    
    // Phase B: Special styling for Research Efficiency techs
    if (isResearchEfficiency) {
        card.className += ' research-efficiency-tech';
        // Add visual indicator
        const efficiencyBadge = document.createElement('div');
        efficiencyBadge.style.cssText = 'font-size: 10px; color: var(--accent); margin-top: 4px; font-weight: bold;';
        efficiencyBadge.textContent = '⚡ Meta-Prestige Tech';
        card.appendChild(efficiencyBadge);
    }
    
    if (status === 'available' && !tech.researched) {
        card.addEventListener('click', () => startResearch(tech.id, tech.sacrificial_inputs));
    }
    
    return card;
}

async function startResearch(techId, sacrificialInputs = {}) {
    try {
        // Phase A: Build sacrificed_items list from sacrificial_inputs
        // For now, use normal rarity for all items (UI can be enhanced later)
        const sacrificedItems = [];
        for (const [itemType, qty] of Object.entries(sacrificialInputs)) {
            for (let i = 0; i < qty; i++) {
                sacrificedItems.push({
                    type: itemType,
                    rarity: "normal"  // Default rarity (UI can allow selection later)
                });
            }
        }
        
        const response = await fetch(`${API_BASE}/game/research/start`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ 
                tech_id: techId,
                sacrificed_items: sacrificedItems
            })
        });
        const data = await response.json();
        
        if (data.success) {
            showStatus('Research started!', 'success');
            loadResearch();
        } else {
            showStatus(data.error, 'error');
        }
    } catch (error) {
        showStatus('Failed to start research', 'error');
        console.error('Research error:', error);
    }
}

async function pauseResearch() {
    try {
        const response = await fetch(`${API_BASE}/game/research/pause`, { method: 'POST' });
        const data = await response.json();
        if (data.success) {
            showStatus('Research paused', 'success');
            loadResearch();
        }
    } catch (error) {
        console.error('Pause error:', error);
    }
}

async function resumeResearch() {
    try {
        const response = await fetch(`${API_BASE}/game/research/resume`, { method: 'POST' });
        const data = await response.json();
        if (data.success) {
            showStatus('Research resumed', 'success');
            loadResearch();
        }
    } catch (error) {
        console.error('Resume error:', error);
    }
}

async function cancelResearch() {
    if (!confirm('Cancel current research? Progress will be lost.')) return;
    
    try {
        const response = await fetch(`${API_BASE}/game/research/cancel`, { method: 'POST' });
        const data = await response.json();
        if (data.success) {
            showStatus('Research cancelled', 'success');
            loadResearch();
        }
    } catch (error) {
        console.error('Cancel error:', error);
    }
}

// Phase C: Salvage functions
async function loadSalvageStatus() {
    // Phase C: Load salvage operation status
    fetch(`${API_BASE}/game/salvage/status`)
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                const card = document.getElementById('salvageStatusCard');
                if (!card) return;
                
                if (data.salvage_status) {
                    const status = data.salvage_status;
                    const hoursRemaining = status.hours_remaining.toFixed(1);
                    card.innerHTML = `
                        <div class="tech-card-header">
                            <span class="tech-card-name">Salvage Operation</span>
                            <span class="tech-card-status ${status.is_paused ? 'locked' : 'available'}">
                                ${status.is_paused ? 'PAUSED' : 'IN PROGRESS'}
                            </span>
                        </div>
                        <div class="tech-card-description">
                            Researchers: ${status.researcher_count} | 
                            Time: ${hoursRemaining}h remaining
                        </div>
                        <div class="tech-card-progress">
                            <div class="progress-bar">
                                <div class="progress-fill" style="width: ${status.progress}%"></div>
                            </div>
                            <div style="margin-top: 4px; font-size: 11px; color: var(--text-dim);">
                                ${status.progress.toFixed(1)}% complete
                            </div>
                        </div>
                        <div class="status-actions">
                            ${status.is_paused ? 
                                `<button class="btn-small" onclick="resumeSalvage()">Resume</button>` :
                                `<button class="btn-small" onclick="pauseSalvage()">Pause</button>`
                            }
                            <button class="btn-small" onclick="cancelSalvage()">Cancel</button>
                        </div>
                        <div style="margin-top: 8px; font-size: 11px; color: var(--text-dim);">
                            Expected yield: ${status.expected_yield.cycles.toFixed(0)} cycles, 
                            ${status.expected_yield.bitcoins.toFixed(0)} bitcoins, 
                            ${status.expected_yield.silicon.toFixed(0)} silicon
                        </div>
                    `;
                } else {
                    // No active salvage - show start button
                    card.innerHTML = `
                        <div class="tech-card-description">
                            Manual salvage converts graveyard items to resources (50% efficiency).
                            Requires researchers and 24 hours.
                        </div>
                        <button class="btn-small" onclick="startSalvage()">Start Salvage</button>
                    `;
                }
            }
        })
        .catch(error => {
            console.error('Error loading salvage status:', error);
        });
}

async function startSalvage() {
    // Phase C: Start a salvage operation
    // Get available researchers
    fetch(`${API_BASE}/game/state`)
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                const stats = data.stats;
                const researchers = stats.researchers || 0;
                
                if (researchers === 0) {
                    alert('No researchers available');
                    return;
                }
                
                // Get researcher IDs (simplified - just use first N researchers)
                // In a real UI, you'd let the user select which researchers
                const researcherIds = [];
                // For now, just start with available researchers
                // TODO: Add UI to select specific researchers
                
                fetch(`${API_BASE}/game/salvage/start`, {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({researcher_ids: researcherIds})
                })
                .then(response => response.json())
                .then(data => {
                    if (data.success) {
                        loadResearch(); // Refresh research view
                    } else {
                        alert('Failed to start salvage: ' + data.error);
                    }
                });
            }
        });
}

async function pauseSalvage() {
    // Phase C: Pause salvage operation
    // TODO: Implement pause endpoint
    alert('Pause not yet implemented');
}

async function resumeSalvage() {
    // Phase C: Resume salvage operation
    // TODO: Implement resume endpoint
    alert('Resume not yet implemented');
}

async function cancelSalvage() {
    // Phase C: Cancel salvage operation
    // TODO: Implement cancel endpoint
    alert('Cancel not yet implemented');
}

// Status Functions
async function loadStatus() {
    loadCombatStatus();
    loadGraveyardStatus();
    loadEquipmentMaintenance();
    loadTrainingStatus();
    loadWeaverStatus();
    loadAlchemistStatus();
    updatePulseStatus();
}

async function loadCombatStatus() {
    try {
        const response = await fetch(`${API_BASE}/game/combat`);
        const data = await response.json();
        
        if (data.success) {
            if (data.active) {
                document.getElementById('combatStatus').textContent = `Turn ${data.turn} - ${data.defenders} vs ${data.raiders}`;
                document.getElementById('combatActions').style.display = 'flex';
                document.getElementById('raidsQueued').textContent = '0';
                
                // Show physical combat details
                const physicalDetails = document.getElementById('physicalCombatDetails');
                const physicalStats = document.getElementById('physicalCombatStats');
                if (physicalDetails && physicalStats && data.physical_stats) {
                    physicalDetails.style.display = 'block';
                    
                    // Render physical combat matchups
                    if (data.physical_stats.length > 0) {
                        physicalStats.innerHTML = data.physical_stats.map(stat => `
                            <div class="physical-combat-matchup" style="margin-bottom: var(--spacing-sm); padding: var(--spacing-sm); background: var(--bg-secondary); border-radius: 4px;">
                                <div style="font-weight: 600; margin-bottom: 4px;">
                                    ${stat.raider_name} (${stat.raider_size.toUpperCase()}) vs ${stat.defender_name} (${stat.defender_size.toUpperCase()})
                                </div>
                                <div style="font-size: 11px; display: grid; grid-template-columns: 1fr 1fr; gap: 4px;">
                                    <div><span style="color: var(--text-dim);">Hit Chance:</span> <span style="color: var(--success);">${stat.hit_chance.toFixed(1)}%</span></div>
                                    <div><span style="color: var(--text-dim);">Signature:</span> ${stat.signature_radius.toFixed(2)}</div>
                                    <div><span style="color: var(--text-dim);">Tracking:</span> ${stat.tracking_ability.toFixed(2)}</div>
                                    <div><span style="color: var(--text-dim);">Evasion:</span> ${stat.base_evasion.toFixed(2)}</div>
                                </div>
                            </div>
                        `).join('');
                    } else {
                        physicalStats.innerHTML = '<div style="font-size: 11px; color: var(--text-dim);">No active matchups</div>';
                    }
                }
            } else {
                document.getElementById('combatStatus').textContent = 'No active combat';
                document.getElementById('combatActions').style.display = 'none';
                document.getElementById('raidsQueued').textContent = data.raids_queued || '0';
                
                // Hide physical combat details
                const physicalDetails = document.getElementById('physicalCombatDetails');
                if (physicalDetails) {
                    physicalDetails.style.display = 'none';
                }
            }
        }
    } catch (error) {
        console.error('Failed to load combat status:', error);
    }
}

async function loadGraveyardStatus() {
    try {
        const response = await fetch(`${API_BASE}/game/graveyard`);
        const data = await response.json();
        
        if (data.success) {
            const stats = data.stats;
            document.getElementById('graveyardDeadCount').textContent = stats.dead_drones || 0;
            document.getElementById('graveyardHarvestable').textContent = stats.harvestable || 0;
            document.getElementById('graveyardValue').textContent = (stats.total_value || 0).toFixed(0);
            document.getElementById('graveyardPotentialCycles').textContent = (stats.potential_cycles || 0).toFixed(1);
            document.getElementById('graveyardPotentialBitcoins').textContent = (stats.potential_bitcoins || 0).toFixed(1);
            document.getElementById('graveyardPotentialSilicon').textContent = (stats.potential_silicon || 0).toFixed(1);
        }
        
        // Render dead drones list
        if (data.dead_drones && Array.isArray(data.dead_drones)) {
            renderGraveyardDrones(data.dead_drones);
        }
    } catch (error) {
        console.error('Failed to load graveyard status:', error);
    }
}

function renderGraveyardDrones(deadDrones) {
    const container = document.getElementById('graveyardDronesList');
    if (!container) return;
    
    if (deadDrones.length === 0) {
        container.innerHTML = '<div class="graveyard-empty">No dead drones in graveyard</div>';
        return;
    }
    
    container.innerHTML = deadDrones.map(drone => {
        const rarityClass = `rarity-${drone.rarity || 'normal'}`;
        const harvestedClass = drone.is_harvested ? 'harvested' : 'available';
        const harvestingBadge = drone.currently_harvesting ? 
            `<span class="harvesting-badge harvesting-${drone.currently_harvesting}">Harvesting: ${drone.currently_harvesting}</span>` : 
            '<span class="harvesting-badge">Not being harvested</span>';
        
        return `
            <div class="graveyard-drone-card ${harvestedClass}">
                <div class="graveyard-drone-header">
                    <span class="graveyard-drone-name">${drone.name}</span>
                    <span class="graveyard-drone-size">${drone.size.toUpperCase()}</span>
                    <span class="graveyard-drone-rarity ${rarityClass}">${(drone.rarity || 'wild').toUpperCase()}</span>
                </div>
                <div class="graveyard-drone-info">
                    ${harvestingBadge}
                    ${drone.is_harvested ? 
                        `<div class="graveyard-drone-status">Harvested as: ${drone.extracted_resource_type || 'unknown'}</div>` :
                        `<div class="graveyard-drone-potentials">
                            <span>Cycles: ${drone.potential_cycles.toFixed(1)}</span>
                            <span>Bitcoins: ${drone.potential_bitcoins.toFixed(1)}</span>
                            <span>Silicon: ${drone.potential_silicon.toFixed(1)}</span>
                        </div>`
                    }
                    <div class="graveyard-drone-decay">
                        <span>Decay: ${(100 - drone.decay_progress).toFixed(1)}% remaining</span>
                        <div class="decay-bar">
                            <div class="decay-fill" style="width: ${drone.decay_progress}%"></div>
                        </div>
                    </div>
                </div>
            </div>
        `;
    }).join('');
}

async function loadEquipmentMaintenance() {
    try {
        const response = await fetch(`${API_BASE}/game/equipment/maintenance`);
        const data = await response.json();
        
        if (data.success) {
            document.getElementById('equipmentTotalValue').textContent = (data.total_equipment_value || 0).toFixed(0);
            document.getElementById('equipmentMaintenancePerMin').textContent = (data.total_maintenance_per_minute || 0).toFixed(2);
            document.getElementById('equipmentMaintenancePerHour').textContent = (data.total_maintenance_per_hour || 0).toFixed(2);
            document.getElementById('equipmentMaintenancePerDay').textContent = (data.total_maintenance_per_day || 0).toFixed(2);
            document.getElementById('equipmentPulseMult').textContent = `${(data.pulse_multiplier || 1.0).toFixed(2)}x (${data.pulse_phase || 'unknown'})`;
            
            const canAffordEl = document.getElementById('equipmentCanAfford');
            if (data.can_afford) {
                canAffordEl.textContent = 'Yes';
                canAffordEl.className = 'status-value status-ok';
            } else {
                canAffordEl.textContent = 'No (Equipment Degrading!)';
                canAffordEl.className = 'status-value status-warning';
            }
            
            // Render per-drone breakdown
            if (data.per_drone && Array.isArray(data.per_drone)) {
                renderEquipmentDrones(data.per_drone);
            }
        }
    } catch (error) {
        console.error('Failed to load equipment maintenance:', error);
    }
}

function renderEquipmentDrones(drones) {
    const container = document.getElementById('equipmentDronesList');
    if (!container) return;
    
    if (drones.length === 0) {
        container.innerHTML = '<div class="equipment-empty">No drones with equipment</div>';
        return;
    }
    
    container.innerHTML = drones.map(drone => {
        const healthClass = drone.is_destroyed ? 'destroyed' : drone.is_damaged ? 'damaged' : 'healthy';
        const healthColor = drone.health_percent > 75 ? 'var(--success)' : drone.health_percent > 50 ? 'var(--warning)' : 'var(--danger)';
        
        const limbsHtml = Object.entries(drone.equipment_health).map(([limb, health]) => {
            const limbHealthClass = health.percent > 75 ? 'healthy' : health.percent > 50 ? 'damaged' : 'destroyed';
            return `
                <div class="equipment-limb ${limbHealthClass}">
                    <span class="limb-name">${limb.toUpperCase()}:</span>
                    <span class="limb-hp">${health.current}/${health.max} (${health.percent.toFixed(0)}%)</span>
                </div>
            `;
        }).join('');
        
        return `
            <div class="equipment-drone-card ${healthClass}">
                <div class="equipment-drone-header">
                    <span class="equipment-drone-name">${drone.name}</span>
                    <span class="equipment-drone-value">Value: ${drone.equipment_value.toFixed(0)}</span>
                </div>
                <div class="equipment-drone-info">
                    <div class="equipment-maintenance-cost">
                        <span>Maintenance: ${drone.maintenance_per_minute.toFixed(2)}/min (${drone.maintenance_per_hour.toFixed(2)}/hr)</span>
                    </div>
                    <div class="equipment-health-overview">
                        <span>Total HP: ${drone.total_hp}/${drone.max_hp} (${drone.health_percent.toFixed(0)}%)</span>
                        <div class="health-bar">
                            <div class="health-fill" style="width: ${drone.health_percent}%; background: ${healthColor};"></div>
                        </div>
                    </div>
                    <div class="equipment-limbs">
                        ${limbsHtml}
                    </div>
                </div>
            </div>
        `;
    }).join('');
}

async function loadWeaverStatus() {
    try {
        const response = await fetch(`${API_BASE}/game/weaver`);
        const data = await response.json();
        
        if (data.success) {
            document.getElementById('weaverCount').textContent = data.weaver_count;
            document.getElementById('weaverEfficiency').textContent = `${data.weaver_efficiency.toFixed(1)}%`;
            document.getElementById('weaverCycleEfficiency').textContent = `${data.cycle_efficiency.toFixed(1)}%`;
            document.getElementById('weaverSystemEfficiency').textContent = `${data.system_efficiency.toFixed(1)}%`;
            
            // Count enchantments
            const total = data.maintenance_status.total || 0;
            const maintained = data.maintenance_status.maintained || 0;
            const fading = data.maintenance_status.fading || 0;
            
            document.getElementById('weaverActiveEnchantments').textContent = total;
            document.getElementById('weaverMaintained').textContent = maintained;
            document.getElementById('weaverFading').textContent = fading;
            
            // Display enchantments list
            const enchantmentsList = document.getElementById('weaverEnchantmentsList');
            if (enchantmentsList && data.maintenance_status.enchantments) {
                if (data.maintenance_status.enchantments.length === 0) {
                    enchantmentsList.innerHTML = '<div class="empty-state">No active enchantments</div>';
                } else {
                    enchantmentsList.innerHTML = '<h4 class="section-subtitle">Enchantments:</h4>';
                    data.maintenance_status.enchantments.forEach(ench => {
                        const div = document.createElement('div');
                        div.className = 'status-item';
                        const statusClass = ench.is_maintained ? 'status-ok' : 'status-warning';
                        const driftInfo = ench.drift_level > 0 ? ` (Drift: ${(ench.drift_level * 100).toFixed(0)}%)` : '';
                        const entropyInfo = ench.entropy_level > 0 ? ` (Entropy: ${(ench.entropy_level * 100).toFixed(1)}%)` : '';
                        div.innerHTML = `
                            <span class="status-label">${ench.enchantment_type}:</span>
                            <span class="status-value ${statusClass}">${ench.is_maintained ? 'Maintained' : 'Fading'}${driftInfo}${entropyInfo}</span>
                        `;
                        enchantmentsList.appendChild(div);
                    });
                }
            }
            
            // Display specializations
            const specializationsList = document.getElementById('weaverSpecializationsList');
            if (specializationsList && Object.keys(data.specializations).length > 0) {
                specializationsList.innerHTML = '<h4 class="section-subtitle">Specializations:</h4>';
                Object.values(data.specializations).forEach(spec => {
                    const div = document.createElement('div');
                    div.className = 'status-item';
                    div.innerHTML = `
                        <span class="status-label">${spec.name}:</span>
                        <span class="status-value">${spec.specialization}</span>
                    `;
                    specializationsList.appendChild(div);
                });
            } else if (specializationsList) {
                specializationsList.innerHTML = '';
            }
        }
    } catch (error) {
        console.error('Error loading weaver status:', error);
    }
}

async function loadAlchemistStatus() {
    try {
        const response = await fetch(`${API_BASE}/game/alchemist`);
        const data = await response.json();
        
        if (data.success) {
            document.getElementById('alchemistCount').textContent = data.alchemist_count;
            document.getElementById('alchemistEfficiency').textContent = `${data.alchemist_efficiency.toFixed(1)}%`;
            document.getElementById('alchemistCycleEfficiency').textContent = `${data.cycle_efficiency.toFixed(1)}%`;
            document.getElementById('alchemistSystemEfficiency').textContent = `${data.system_efficiency.toFixed(1)}%`;
            
            // Count overclocks
            const total = data.maintenance_status.total || 0;
            const maintained = data.maintenance_status.maintained || 0;
            const fading = data.maintenance_status.fading || 0;
            
            document.getElementById('alchemistActiveOverclocks').textContent = total;
            document.getElementById('alchemistMaintained').textContent = maintained;
            document.getElementById('alchemistFading').textContent = fading;
            
            // Display overclocks list
            const overclocksList = document.getElementById('alchemistOverclocksList');
            if (overclocksList && data.maintenance_status.overclocks) {
                if (data.maintenance_status.overclocks.length === 0) {
                    overclocksList.innerHTML = '<div class="empty-state">No active overclocks</div>';
                } else {
                    overclocksList.innerHTML = '<h4 class="section-subtitle">Overclocks:</h4>';
                    data.maintenance_status.overclocks.forEach(oc => {
                        const div = document.createElement('div');
                        div.className = 'status-item';
                        const statusClass = oc.is_maintained ? 'status-ok' : 'status-warning';
                        const strainInfo = oc.strain_level > 0 ? ` (Strain: ${(oc.strain_level * 100).toFixed(1)}%)` : '';
                        const strainRate = oc.strain_rate_per_second !== undefined ? 
                            ` (${oc.strain_rate_per_second > 0 ? '+' : ''}${(oc.strain_rate_per_second * 100).toFixed(2)}%/sec)` : '';
                        div.innerHTML = `
                            <span class="status-label">${oc.rarity} ${oc.stat_type}:</span>
                            <span class="status-value ${statusClass}">${oc.is_maintained ? 'Maintained' : 'Fading'}${strainInfo}${strainRate}</span>
                        `;
                        overclocksList.appendChild(div);
                    });
                }
            }
            
            // Display specializations
            const specializationsList = document.getElementById('alchemistSpecializationsList');
            if (specializationsList && Object.keys(data.specializations).length > 0) {
                specializationsList.innerHTML = '<h4 class="section-subtitle">Specializations:</h4>';
                Object.values(data.specializations).forEach(spec => {
                    const div = document.createElement('div');
                    div.className = 'status-item';
                    div.innerHTML = `
                        <span class="status-label">${spec.name}:</span>
                        <span class="status-value">${spec.specialization}</span>
                    `;
                    specializationsList.appendChild(div);
                });
            } else if (specializationsList) {
                specializationsList.innerHTML = '';
            }
        }
    } catch (error) {
        console.error('Error loading alchemist status:', error);
    }
}

async function loadTrainingStatus() {
    try {
        const response = await fetch(`${API_BASE}/game/training`);
        const data = await response.json();
        
        if (data.success) {
            const sessions = data.sessions;
            document.getElementById('trainingSessionsCount').textContent = sessions.length;
            
            const list = document.getElementById('trainingSessionsList');
            list.innerHTML = '';
            
            sessions.forEach(session => {
                const item = document.createElement('div');
                item.className = 'status-item';
                item.style.flexDirection = 'column';
                item.style.alignItems = 'flex-start';
                item.innerHTML = `
                    <div style="font-weight: 600; margin-bottom: 4px;">${session.drone_name}</div>
                    <div style="font-size: 11px; color: var(--text-dim);">
                        Training: ${session.stats.join(', ')} | 
                        ${session.hours_elapsed.toFixed(1)}h / ${session.hours_committed}h
                        (${session.completion.toFixed(1)}%)
                    </div>
                    <div style="font-size: 11px; margin-top: 4px;">
                        <span style="color: var(--success);">Success: ${session.stat_chance.toFixed(1)}%</span> | 
                        <span style="color: var(--warning);">Injury: ${session.injury_chance.toFixed(1)}%</span> | 
                        <span style="color: var(--danger);">Death: ${session.death_chance.toFixed(1)}%</span>
                    </div>
                `;
                list.appendChild(item);
            });
        }
    } catch (error) {
        console.error('Failed to load training status:', error);
    }
}

function updatePulseStatus() {
    const stats = gameState.stats;
    if (!stats) return;
    
    const phaseEl = document.getElementById('pulsePhase');
    const yearEl = document.getElementById('pulseYear');
    const progressEl = document.getElementById('pulseProgress');
    const multEl = document.getElementById('pulseGatheringMult');
    
    if (phaseEl) phaseEl.textContent = stats.pulse_phase || 0;
    if (yearEl) yearEl.textContent = stats.pulse_year || 0;
    if (progressEl) progressEl.textContent = `${(stats.pulse_progress || 0).toFixed(1)}%`;
    if (multEl) multEl.textContent = `${(stats.pulse_gathering_mult || 1.0).toFixed(2)}x`;
}

// Training Modal
function setupTrainingModal() {
    const modal = document.getElementById('trainingModal');
    if (!modal) return;
    
    const closeBtn = document.getElementById('trainingModalClose');
    const cancelBtn = document.getElementById('trainingModalCancel');
    const startBtn = document.getElementById('trainingModalStart');
    const droneSelect = document.getElementById('trainingDroneSelect');
    const hoursInput = document.getElementById('trainingHours');
    const checkboxes = document.querySelectorAll('#trainingModal input[type="checkbox"]');
    
    // Update preview when inputs change
    function updatePreview() {
        const droneId = droneSelect.value;
        const hours = parseInt(hoursInput.value) || 1;
        const selectedStats = Array.from(checkboxes).filter(cb => cb.checked).map(cb => cb.value);
        
        const preview = document.getElementById('trainingPreview');
        if (!preview) return;
        
        if (!droneId || selectedStats.length === 0) {
            preview.innerHTML = '<div class="preview-item">Select a drone and stats to see preview</div>';
            return;
        }
        
        // Calculate risks (simplified - actual calculation is server-side)
        const statChance = Math.min(100, hours * 4.166);
        const injuryChance = hours * 1.0;
        const deathChance = hours * 0.1;
        
        // Compound risk for multiple stats
        const numStats = selectedStats.length;
        const totalInjuryChance = (1 - Math.pow(1 - injuryChance/100, numStats)) * 100;
        const totalDeathChance = (1 - Math.pow(1 - deathChance/100, numStats)) * 100;
        
        preview.innerHTML = `
            <div class="preview-item">
                <span class="preview-label">Training:</span>
                <span class="preview-value">${selectedStats.join(', ')} for ${hours} hours</span>
            </div>
            <div class="preview-item">
                <span class="preview-label">Stat Gain Chance:</span>
                <span class="preview-value" style="color: var(--success);">${statChance.toFixed(1)}%</span>
            </div>
            <div class="preview-item">
                <span class="preview-label">Injury Risk:</span>
                <span class="preview-value preview-warning">${totalInjuryChance.toFixed(1)}%</span>
            </div>
            <div class="preview-item">
                <span class="preview-label">Death Risk:</span>
                <span class="preview-value preview-danger">${totalDeathChance.toFixed(1)}%</span>
            </div>
        `;
    }
    
    if (droneSelect) droneSelect.addEventListener('change', updatePreview);
    if (hoursInput) hoursInput.addEventListener('input', updatePreview);
    checkboxes.forEach(cb => cb.addEventListener('change', updatePreview));
    
    // Populate drone select
    function populateDrones() {
        if (!droneSelect) return;
        droneSelect.innerHTML = '<option value="">-- Select Drone --</option>';
        gameState.drones.forEach(drone => {
            const option = document.createElement('option');
            option.value = drone.id;
            option.textContent = drone.name;
            droneSelect.appendChild(option);
        });
    }
    
    // Start training
    if (startBtn) {
        startBtn.addEventListener('click', async () => {
            const droneId = droneSelect.value;
            const hours = parseInt(hoursInput.value) || 1;
            const selectedStats = Array.from(checkboxes).filter(cb => cb.checked).map(cb => cb.value);
            
            if (!droneId || selectedStats.length === 0) {
                showStatus('Select a drone and at least one stat', 'error');
                return;
            }
            
            try {
                const response = await fetch(`${API_BASE}/game/training/start`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ drone_id: droneId, stats: selectedStats, hours })
                });
                const data = await response.json();
                
                if (data.success) {
                    showStatus('Training started!', 'success');
                    modal.classList.remove('active');
                    loadDrones();
                    loadStatus();
                } else {
                    showStatus(data.error, 'error');
                }
            } catch (error) {
                showStatus('Failed to start training', 'error');
                console.error('Training error:', error);
            }
        });
    }
    
    // Close handlers
    [closeBtn, cancelBtn].forEach(btn => {
        if (btn) {
            btn.addEventListener('click', () => {
                modal.classList.remove('active');
            });
        }
    });
    
    modal.addEventListener('click', (e) => {
        if (e.target === modal) modal.classList.remove('active');
    });
    
    // Open modal button
    const trainBtn = document.getElementById('trainDronesBtn');
    if (trainBtn) {
        trainBtn.addEventListener('click', () => {
            populateDrones();
            modal.classList.add('active');
        });
    }
}

// Hardware Assembly Modal
function setupHardwareModal() {
    const modal = document.getElementById('hardwareModal');
    if (!modal) return;
    
    const closeBtn = document.getElementById('hardwareModalClose');
    const cancelBtn = document.getElementById('hardwareModalCancel');
    const assembleBtn = document.getElementById('hardwareModalAssemble');
    const headSelect = document.getElementById('hardwareHeadSelect');
    const torsoSelect = document.getElementById('hardwareTorsoSelect');
    const armsSelect = document.getElementById('hardwareArmsSelect');
    const legsSelect = document.getElementById('hardwareLegsSelect');
    const preview = document.getElementById('hardwarePreview');
    
    // Update preview when selections change
    async function updateHardwarePreview() {
        const headId = headSelect.value;
        const torsoId = torsoSelect.value;
        const armsId = armsSelect.value;
        const legsId = legsSelect.value;
        
        if (!headId || !torsoId || !armsId) {
            preview.innerHTML = '<div class="preview-item">Select head drone, torso, and arms to see assembly preview</div>';
            return;
        }
        
        try {
            const response = await fetch(`${API_BASE}/game/hardware/calculate`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    head_drone_id: headId,
                    torso_limb_loot_id: torsoId,
                    arms_limb_loot_id: armsId,
                    legs_limb_loot_id: legsId || null
                })
            });
            const data = await response.json();
            
            if (data.success) {
                const canAffordClass = data.can_afford ? 'preview-success' : 'preview-danger';
                preview.innerHTML = `
                    <div class="preview-item">
                        <span class="preview-label">Target Size:</span>
                        <span class="preview-value">${data.target_size.toUpperCase()}</span>
                    </div>
                    <div class="preview-item">
                        <span class="preview-label">Cycles Cost:</span>
                        <span class="preview-value ${canAffordClass}">${data.cycles_cost.toFixed(1)}</span>
                    </div>
                    <div class="preview-item">
                        <span class="preview-label">Bitcoins Cost:</span>
                        <span class="preview-value ${canAffordClass}">${data.bitcoins_cost.toFixed(1)}</span>
                    </div>
                    <div class="preview-item">
                        <span class="preview-label">Assembly Time:</span>
                        <span class="preview-value">${data.time_minutes.toFixed(1)} minutes</span>
                    </div>
                    <div class="preview-item">
                        <span class="preview-label">⚠️ Warning:</span>
                        <span class="preview-value preview-warning">Head drone will be CONSUMED</span>
                    </div>
                    ${!data.can_afford ? '<div class="preview-item preview-danger">Cannot afford assembly costs!</div>' : ''}
                `;
            } else {
                preview.innerHTML = `<div class="preview-item preview-danger">Error: ${data.error}</div>`;
            }
        } catch (error) {
            preview.innerHTML = '<div class="preview-item preview-danger">Failed to calculate assembly cost</div>';
            console.error('Hardware preview error:', error);
        }
    }
    
    if (headSelect) headSelect.addEventListener('change', updateHardwarePreview);
    if (torsoSelect) torsoSelect.addEventListener('change', updateHardwarePreview);
    if (armsSelect) armsSelect.addEventListener('change', updateHardwarePreview);
    if (legsSelect) legsSelect.addEventListener('change', updateHardwarePreview);
    
    // Populate selects
    function populateHardwareSelects() {
        // Populate head select (small drones only)
        if (headSelect) {
            headSelect.innerHTML = '<option value="">-- Select Small Drone --</option>';
            gameState.drones.forEach(drone => {
                if (!drone.is_alive) return;
                if (drone.equipment && drone.equipment.get_size().value === 'small') {
                    const option = document.createElement('option');
                    option.value = drone.id;
                    const totalStats = Object.values(drone.stats).reduce((a, b) => a + b, 0);
                    option.textContent = `${drone.name} (${totalStats} stats)`;
                    headSelect.appendChild(option);
                }
            });
        }
        
        // Populate limb selects from capture inventory
        if (torsoSelect) {
            torsoSelect.innerHTML = '<option value="">-- Select Torso --</option>';
            if (gameState.capture && gameState.capture.limb_inventory) {
                gameState.capture.limb_inventory.forEach((loot, index) => {
                    if (loot.limb_type === 'torso') {
                        const option = document.createElement('option');
                        option.value = `${loot.limb_type}_${loot.size}_${loot.tier}_${index}`;
                        option.textContent = `${loot.size.toUpperCase()} ${loot.tier.toUpperCase()} Torso`;
                        option.dataset.index = index;
                        torsoSelect.appendChild(option);
                    }
                });
            }
        }
        
        if (armsSelect) {
            armsSelect.innerHTML = '<option value="">-- Select Arms --</option>';
            if (gameState.capture && gameState.capture.limb_inventory) {
                gameState.capture.limb_inventory.forEach((loot, index) => {
                    if (loot.limb_type === 'arms') {
                        const option = document.createElement('option');
                        option.value = `${loot.limb_type}_${loot.size}_${loot.tier}_${index}`;
                        option.textContent = `${loot.size.toUpperCase()} ${loot.tier.toUpperCase()} Arms`;
                        option.dataset.index = index;
                        armsSelect.appendChild(option);
                    }
                });
            }
        }
        
        if (legsSelect) {
            legsSelect.innerHTML = '<option value="">-- Select Legs (Optional) --</option>';
            if (gameState.capture && gameState.capture.limb_inventory) {
                gameState.capture.limb_inventory.forEach((loot, index) => {
                    if (loot.limb_type === 'legs') {
                        const option = document.createElement('option');
                        option.value = `${loot.limb_type}_${loot.size}_${loot.tier}_${index}`;
                        option.textContent = `${loot.size.toUpperCase()} ${loot.tier.toUpperCase()} Legs`;
                        option.dataset.index = index;
                        legsSelect.appendChild(option);
                    }
                });
            }
        }
    }
    
    // Assemble button
    if (assembleBtn) {
        assembleBtn.addEventListener('click', async () => {
            const headId = headSelect.value;
            const torsoId = torsoSelect.value;
            const armsId = armsSelect.value;
            const legsId = legsSelect.value;
            
            if (!headId || !torsoId || !armsId) {
                showStatus('Select head drone, torso, and arms', 'error');
                return;
            }
            
            if (!confirm('Are you sure? The head drone will be CONSUMED when assembly completes!')) {
                return;
            }
            
            try {
                const response = await fetch(`${API_BASE}/game/hardware/assemble`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        head_drone_id: headId,
                        torso_limb_loot_id: torsoId,
                        arms_limb_loot_id: armsId,
                        legs_limb_loot_id: legsId || null
                    })
                });
                const data = await response.json();
                
                if (data.success) {
                    showStatus('Hardware assembly started!', 'success');
                    modal.classList.remove('active');
                    loadDrones();
                    loadGameState();
                    loadCapture(); // Refresh capture inventory
                } else {
                    showStatus(data.error || 'Assembly failed', 'error');
                }
            } catch (error) {
                showStatus('Failed to start assembly', 'error');
                console.error('Hardware error:', error);
            }
        });
    }
    
    // Close handlers
    [closeBtn, cancelBtn].forEach(btn => {
        if (btn) {
            btn.addEventListener('click', () => {
                modal.classList.remove('active');
            });
        }
    });
    
    modal.addEventListener('click', (e) => {
        if (e.target === modal) modal.classList.remove('active');
    });
    
    // Open modal button
    const assembleHardwareBtn = document.getElementById('assembleHardwareBtn');
    if (assembleHardwareBtn) {
        assembleHardwareBtn.addEventListener('click', async () => {
            // Load capture data first
            await loadCapture();
            populateHardwareSelects();
            modal.classList.add('active');
            updateHardwarePreview();
        });
    }
}

// Drone Details
async function showDroneDetails(droneId) {
    const modal = document.getElementById('droneDetailsModal');
    if (!modal) return;
    
    const body = document.getElementById('droneDetailsBody');
    if (!body) return;
    
    const drone = gameState.drones.find(d => d.id === droneId);
    if (!drone) {
        showStatus('Drone not found', 'error');
        return;
    }
    
    const nameEl = document.getElementById('droneDetailsName');
    if (nameEl) nameEl.textContent = drone.name;
    
    let sellButton = '';
    if (drone.is_alive && drone.id) {
        sellButton = `<button class="btn-primary" onclick="sellDrone('${drone.id}')" style="margin-top: var(--spacing-md);">Sell Drone (25% value)</button>`;
    }
    
    // Build equipment display
    let equipmentHtml = '';
    if (drone.equipment) {
        const eq = drone.equipment;
        equipmentHtml = `
            <div class="status-section">
                <h4 class="section-subtitle">Equipment</h4>
                <div class="equipment-grid">
                    ${eq.head ? `
                    <div class="equipment-item">
                        <span class="equipment-label">Head:</span>
                        <span class="equipment-value">${eq.head.type || 'None'} (${eq.head.tier || 'Basic'})</span>
                        <span class="equipment-hp">HP: ${eq.head.hp}/${eq.head.max_hp}</span>
                    </div>
                    ` : '<div class="equipment-item"><span class="equipment-label">Head:</span> <span class="equipment-value">None</span></div>'}
                    ${eq.torso ? `
                    <div class="equipment-item">
                        <span class="equipment-label">Torso:</span>
                        <span class="equipment-value">${eq.torso.type || 'None'} (${eq.torso.tier || 'Basic'})</span>
                        <span class="equipment-hp">HP: ${eq.torso.hp}/${eq.torso.max_hp}</span>
                    </div>
                    ` : '<div class="equipment-item"><span class="equipment-label">Torso:</span> <span class="equipment-value">None</span></div>'}
                    ${eq.arms ? `
                    <div class="equipment-item">
                        <span class="equipment-label">Arms:</span>
                        <span class="equipment-value">${eq.arms.type || 'None'} (${eq.arms.tier || 'Basic'})</span>
                        <span class="equipment-hp">HP: ${eq.arms.hp}/${eq.arms.max_hp}</span>
                    </div>
                    ` : '<div class="equipment-item"><span class="equipment-label">Arms:</span> <span class="equipment-value">None</span></div>'}
                    ${eq.legs ? `
                    <div class="equipment-item">
                        <span class="equipment-label">Legs:</span>
                        <span class="equipment-value">${eq.legs.type || 'None'} (${eq.legs.tier || 'Basic'})</span>
                        <span class="equipment-hp">HP: ${eq.legs.hp}/${eq.legs.max_hp}</span>
                    </div>
                    ` : '<div class="equipment-item"><span class="equipment-label">Legs:</span> <span class="equipment-value">None</span></div>'}
                </div>
                ${eq.stat_bonuses && Object.keys(eq.stat_bonuses).length > 0 ? `
                <div class="equipment-bonuses">
                    <strong>Stat Bonuses:</strong> ${Object.entries(eq.stat_bonuses).map(([stat, val]) => `${stat}: +${val}`).join(', ')}
                </div>
                ` : ''}
            </div>
        `;
    }
    
    // Build inventory display
    let inventoryHtml = '';
    if (drone.inventory !== undefined) {
        const invUsed = drone.inventory_used || 0;
        const invCap = drone.inventory_capacity || 5;
        const invItems = Object.entries(drone.inventory || {}).filter(([k, v]) => v > 0);
        inventoryHtml = `
            <div class="status-section">
                <h4 class="section-subtitle">Inventory (${invUsed}/${invCap})</h4>
                ${invItems.length > 0 ? `
                <div class="inventory-list">
                    ${invItems.map(([resource, amount]) => `
                        <div class="inventory-item">
                            <span class="inventory-resource">${resource}:</span>
                            <span class="inventory-amount">${amount}</span>
                        </div>
                    `).join('')}
                </div>
                ` : '<div class="inventory-empty">Empty</div>'}
            </div>
        `;
    }
    
    // Build rename button
    let renameButton = '';
    if (drone.can_rename && drone.is_alive) {
        renameButton = `<button class="btn-secondary" onclick="showRenameModal('${drone.id}', '${drone.name.replace(/'/g, "\\'")}')" style="margin-top: var(--spacing-sm);">Rename</button>`;
    }
    
    body.innerHTML = `
        <div class="status-card">
            <div class="status-item">
                <span class="status-label">Size:</span>
                <span class="status-value">${(drone.size || 'small').toUpperCase()}</span>
            </div>
            <div class="status-item">
                <span class="status-label">Rarity:</span>
                <span class="status-value rarity-${drone.rarity}">${drone.rarity.toUpperCase()}</span>
            </div>
            ${drone.is_unique ? `
            <div class="status-item">
                <span class="status-label">Unique ID:</span>
                <span class="status-value rarity-unique">${drone.unique_id || 'N/A'}</span>
            </div>
            ` : ''}
            ${drone.is_wild ? `
            <div class="status-item">
                <span class="status-label">Type:</span>
                <span class="status-value">Wild (Cannot rename/train)</span>
            </div>
            ` : ''}
            <div class="status-item">
                <span class="status-label">Job:</span>
                <span class="status-value">${drone.job || 'IDLE'}</span>
            </div>
            <div class="status-item">
                <span class="status-label">HP:</span>
                <span class="status-value">${drone.hp}/${drone.max_hp}${drone.injury_debuff > 0 ? ` <span style="color: var(--danger);">(-${drone.injury_debuff} injury)</span>` : ''}</span>
            </div>
            <div class="status-item">
                <span class="status-label">STR:</span>
                <span class="status-value">${drone.stats.str}</span>
            </div>
            <div class="status-item">
                <span class="status-label">DEX:</span>
                <span class="status-value">${drone.stats.dex}</span>
            </div>
            <div class="status-item">
                <span class="status-label">CON:</span>
                <span class="status-value">${drone.stats.con}</span>
            </div>
            <div class="status-item">
                <span class="status-label">INT:</span>
                <span class="status-value">${drone.stats.int}</span>
            </div>
            <div class="status-item">
                <span class="status-label">WIS:</span>
                <span class="status-value">${drone.stats.wis}</span>
            </div>
            <div class="status-item">
                <span class="status-label">CHA:</span>
                <span class="status-value">${drone.stats.cha}</span>
            </div>
        </div>
        ${equipmentHtml}
        ${inventoryHtml}
        <div class="drone-actions" style="margin-top: var(--spacing-md); display: flex; gap: var(--spacing-sm); flex-wrap: wrap;">
            ${sellButton}
            ${renameButton}
        </div>
    `;
    
    modal.classList.add('active');
    
    const closeBtn = document.getElementById('droneDetailsClose');
    if (closeBtn) {
        closeBtn.onclick = () => modal.classList.remove('active');
    }
    modal.onclick = (e) => {
        if (e.target === modal) modal.classList.remove('active');
    };
}

// Combat controls
document.addEventListener('DOMContentLoaded', () => {
    const pauseBtn = document.getElementById('pauseCombatBtn');
    const resumeBtn = document.getElementById('resumeCombatBtn');
    
    if (pauseBtn) {
        pauseBtn.addEventListener('click', async () => {
            try {
                const response = await fetch(`${API_BASE}/game/combat/pause`, { method: 'POST' });
                const data = await response.json();
                if (data.success) {
                    showStatus('Combat paused', 'success');
                    loadCombatStatus();
                }
            } catch (error) {
                console.error('Pause combat error:', error);
            }
        });
    }
    
    if (resumeBtn) {
        resumeBtn.addEventListener('click', async () => {
            try {
                const response = await fetch(`${API_BASE}/game/combat/resume`, { method: 'POST' });
                const data = await response.json();
                if (data.success) {
                    showStatus('Combat resumed', 'success');
                    loadCombatStatus();
                }
            } catch (error) {
                console.error('Resume combat error:', error);
            }
        });
    }
    
    // Initialize modals
    setupTrainingModal();
    setupHardwareModal();
});

// Rename Drone
let renameDroneId = null;

function showRenameModal(droneId, currentName) {
    const modal = document.getElementById('renameModal');
    const input = document.getElementById('renameInput');
    
    if (!modal || !input) return;
    
    renameDroneId = droneId;
    input.value = currentName;
    input.focus();
    modal.classList.add('active');
    
    // Setup handlers
    const closeBtn = document.getElementById('renameModalClose');
    const cancelBtn = document.getElementById('renameModalCancel');
    const saveBtn = document.getElementById('renameModalSave');
    
    const closeModal = () => {
        modal.classList.remove('active');
        renameDroneId = null;
    };
    
    if (closeBtn) closeBtn.onclick = closeModal;
    if (cancelBtn) cancelBtn.onclick = closeModal;
    
    if (saveBtn) {
        saveBtn.onclick = async () => {
            const newName = input.value.trim();
            if (!newName) {
                showStatus('Name cannot be empty', 'error');
                return;
            }
            
            try {
                const response = await fetch(`${API_BASE}/game/drones/${renameDroneId}/rename`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ name: newName })
                });
                const data = await response.json();
                
                if (data.success) {
                    showStatus(data.message, 'success');
                    closeModal();
                    loadDrones();
                    // Refresh drone details if open
                    if (renameDroneId) {
                        showDroneDetails(renameDroneId);
                    }
                } else {
                    showStatus(data.error || 'Failed to rename', 'error');
                }
            } catch (error) {
                showStatus('Failed to rename drone', 'error');
                console.error('Rename error:', error);
            }
        };
    }
    
    // Enter key to save
    input.onkeypress = (e) => {
        if (e.key === 'Enter' && saveBtn) {
            saveBtn.click();
        }
    };
    
    modal.onclick = (e) => {
        if (e.target === modal) closeModal();
    };
}

// Sell Drone
async function sellDrone(droneId) {
    if (!confirm('Sell this drone for 25% of its total value?')) return;
    
    try {
        const response = await fetch(`${API_BASE}/game/drones/${droneId}/sell`, {
            method: 'POST'
        });
        const data = await response.json();
        
        if (data.success) {
            showStatus(data.message, 'success');
            loadDrones();
            loadGameState();
            // Close drone details modal
            const modal = document.getElementById('droneDetailsModal');
            if (modal) modal.classList.remove('active');
        } else {
            showStatus(data.error || 'Failed to sell drone', 'error');
        }
    } catch (error) {
        showStatus('Failed to sell drone', 'error');
        console.error('Sell error:', error);
    }
}

// Uniques Functions
async function loadUniques() {
    try {
        const response = await fetch(`${API_BASE}/game/uniques`);
        const data = await response.json();
        
        if (data.success) {
            renderUniquesView(data);
        }
    } catch (error) {
        console.error('Failed to load uniques:', error);
    }
}

function renderUniquesView(data) {
    const { unique_drones, slots, memorialized } = data;
    
    // Update stats
    document.getElementById('uniquesViewStats').textContent = 
        `${unique_drones.length} unique / ${memorialized.length} memorialized`;
    
    // Render slots
    const slotsGrid = document.getElementById('uniqueSlotsGrid');
    slotsGrid.innerHTML = '';
    
    const slotAreas = ['defense', 'training', 'graveyard', 'research', 'crafting', 'hardware'];
    slotAreas.forEach(area => {
        const slot = slots[area];
        const card = document.createElement('div');
        card.className = `unique-slot-card ${slot.occupied ? 'has-unique' : ''}`;
        
        let droneName = 'Empty';
        let bonusesHtml = '';
        if (slot.occupied && slot.bonuses) {
            const drone = unique_drones.find(d => d.id === slot.unique_drone_id);
            droneName = drone ? drone.name : 'Unknown';
            
            const bonusList = Object.entries(slot.bonuses).map(([key, value]) => {
                const displayName = key.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
                return `${displayName}: +${value.toFixed(1)}%`;
            }).join(', ');
            
            bonusesHtml = `<div class="unique-slot-bonuses">${bonusList || 'No bonuses'}</div>`;
        }
        
        card.innerHTML = `
            <div class="unique-slot-card-header">
                <span class="unique-slot-name">${area.charAt(0).toUpperCase() + area.slice(1)}</span>
                <span class="unique-slot-status ${slot.occupied ? 'occupied' : ''}">
                    ${slot.occupied ? 'OCCUPIED' : 'EMPTY'}
                </span>
            </div>
            <div class="unique-slot-drone">${droneName}</div>
            ${bonusesHtml}
            <div class="unique-slot-actions">
                ${slot.occupied ? 
                    `<button class="btn-small" onclick="removeUniqueFromSlot('${area}')">Remove</button>` :
                    `<button class="btn-small" onclick="openUniqueSlotModal('${area}')">Assign</button>`
                }
            </div>
        `;
        slotsGrid.appendChild(card);
    });
    
    // Render active uniques
    const activeList = document.getElementById('activeUniquesList');
    activeList.innerHTML = '';
    
    if (unique_drones.length === 0) {
        activeList.innerHTML = '<div class="empty-state">No active Unique drones</div>';
    } else {
        unique_drones.forEach(unique => {
            const card = document.createElement('div');
            card.className = 'unique-card';
            card.innerHTML = `
                <div class="unique-card-info">
                    <div class="unique-card-name">${unique.name}${unique.unique_id ? `#${unique.unique_id.split('#')[1] || ''}` : ''}</div>
                    <div class="unique-card-details">
                        HP: ${unique.hp}/${unique.max_hp} | Job: ${unique.job || 'IDLE'} | 
                        Stats: ${Object.values(unique.stats).reduce((a, b) => a + b, 0)}
                    </div>
                </div>
                <div class="unique-card-actions">
                    <button class="btn-small" onclick="showDroneDetails('${unique.id}')">Details</button>
                </div>
            `;
            activeList.appendChild(card);
        });
    }
    
    // Render memorialized
    const memorialList = document.getElementById('memorializedList');
    memorialList.innerHTML = '';
    
    if (memorialized.length === 0) {
        memorialList.innerHTML = '<div class="empty-state">No memorialized Unique drones</div>';
    } else {
        memorialized.forEach(memorial => {
            const card = document.createElement('div');
            card.className = 'memorialized-card';
            const date = new Date(memorial.date_died * 1000).toLocaleDateString();
            card.innerHTML = `
                <div class="unique-card-info">
                    <div class="unique-card-name">${memorial.name}${memorial.unique_id ? `#${memorial.unique_id.split('#')[1] || ''}` : ''}</div>
                    <div class="unique-card-details">
                        Died: ${date} | Cause: ${memorial.cause_of_death} | 
                        Final Stats: ${Object.values(memorial.stats_at_death).reduce((a, b) => a + b, 0)}
                    </div>
                </div>
            `;
            memorialList.appendChild(card);
        });
    }
}

function openUniqueSlotModal(area) {
    const modal = document.getElementById('uniqueSlotModal');
    const title = document.getElementById('uniqueSlotModalTitle');
    const select = document.getElementById('uniqueSlotDroneSelect');
    
    if (!modal || !title || !select) return;
    
    title.textContent = `Assign Unique to ${area.charAt(0).toUpperCase() + area.slice(1)} Slot`;
    
    // Populate with uniques not already in slots
    select.innerHTML = '<option value="">-- Select Unique Drone --</option>';
    gameState.drones.forEach(drone => {
        if (drone.is_unique && drone.is_alive && drone.unique_id) {
            const option = document.createElement('option');
            option.value = drone.id;
            option.textContent = `${drone.name}${drone.unique_id ? `#${drone.unique_id.split('#')[1] || ''}` : ''}`;
            select.appendChild(option);
        }
    });
    
    // Store area for later
    modal.dataset.area = area;
    modal.classList.add('active');
}

async function removeUniqueFromSlot(area) {
    if (!confirm('Remove Unique from this slot?')) return;
    
    try {
        const response = await fetch(`${API_BASE}/game/uniques/slot/remove`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ area })
        });
        const data = await response.json();
        
        if (data.success) {
            showStatus('Unique removed from slot', 'success');
            loadUniques();
        } else {
            showStatus(data.error || 'Failed to remove', 'error');
        }
    } catch (error) {
        showStatus('Failed to remove Unique', 'error');
        console.error('Remove error:', error);
    }
}

// Settings Functions
async function loadSettings() {
    try {
        const response = await fetch(`${API_BASE}/game/settings`);
        const data = await response.json();
        
        if (data.success) {
            // Update toggles
            const raidsToggle = document.getElementById('raidsEnabledToggle');
            if (raidsToggle) raidsToggle.checked = data.raids_enabled;
            
            // Update loot box info
            document.getElementById('lootBoxPoolCount').textContent = data.loot_box_pool || 0;
            
            const timerSeconds = Math.max(0, data.loot_box_interval - (data.loot_box_timer || 0));
            const minutes = Math.floor(timerSeconds / 60);
            const seconds = Math.floor(timerSeconds % 60);
            document.getElementById('lootBoxTimer').textContent = `${minutes}:${seconds.toString().padStart(2, '0')}`;
            
            document.getElementById('totalCyclesSunk').textContent = (data.total_cycles_sunk || 0).toFixed(0);
            
            // Update game info
            const stats = gameState.stats;
            if (stats) {
                const hours = Math.floor(stats.time_played / 3600);
                const mins = Math.floor((stats.time_played % 3600) / 60);
                document.getElementById('settingsTimePlayed').textContent = `${hours}:${mins.toString().padStart(2, '0')}`;
                document.getElementById('settingsTotalDrones').textContent = stats.total_drones || 0;
            }
        }
    } catch (error) {
        console.error('Failed to load settings:', error);
    }
}

// Setup settings toggles
document.addEventListener('DOMContentLoaded', () => {
    const raidsToggle = document.getElementById('raidsEnabledToggle');
    if (raidsToggle) {
        raidsToggle.addEventListener('change', async (e) => {
            try {
                const response = await fetch(`${API_BASE}/game/settings/raids`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ enabled: e.target.checked })
                });
                const data = await response.json();
                if (data.success) {
                    showStatus(data.message, 'success');
                }
            } catch (error) {
                console.error('Toggle raids error:', error);
            }
        });
    }
    
    // Unique slot modal
    const uniqueSlotModal = document.getElementById('uniqueSlotModal');
    if (uniqueSlotModal) {
        const closeBtn = document.getElementById('uniqueSlotModalClose');
        const cancelBtn = document.getElementById('uniqueSlotModalCancel');
        const assignBtn = document.getElementById('uniqueSlotModalAssign');
        const select = document.getElementById('uniqueSlotDroneSelect');
        
        [closeBtn, cancelBtn].forEach(btn => {
            if (btn) {
                btn.addEventListener('click', () => {
                    uniqueSlotModal.classList.remove('active');
                });
            }
        });
        
        if (assignBtn && select) {
            assignBtn.addEventListener('click', async () => {
                const droneId = select.value;
                const area = uniqueSlotModal.dataset.area;
                
                if (!droneId || !area) {
                    showStatus('Select a Unique drone', 'error');
                    return;
                }
                
                try {
                    const response = await fetch(`${API_BASE}/game/uniques/slot/place`, {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ unique_drone_id: droneId, area })
                    });
                    const data = await response.json();
                    
                    if (data.success) {
                        showStatus('Unique assigned to slot', 'success');
                        uniqueSlotModal.classList.remove('active');
                        loadUniques();
                    } else {
                        showStatus(data.error || 'Failed to assign', 'error');
                    }
                } catch (error) {
                    showStatus('Failed to assign Unique', 'error');
                    console.error('Assign error:', error);
                }
            });
        }
        
        uniqueSlotModal.addEventListener('click', (e) => {
            if (e.target === uniqueSlotModal) uniqueSlotModal.classList.remove('active');
        });
    }
});

// Check for pending Unique deaths (only once per check, not every update)
let lastUniqueDeathCheck = 0;
const UNIQUE_DEATH_CHECK_INTERVAL = 5000; // Check every 5 seconds

async function checkPendingUniqueDeath() {
    const now = Date.now();
    if (now - lastUniqueDeathCheck < UNIQUE_DEATH_CHECK_INTERVAL) {
        return; // Don't check too frequently
    }
    lastUniqueDeathCheck = now;
    
    // Only check if death modal isn't already open
    const modal = document.getElementById('uniqueDeathModal');
    if (modal && modal.classList.contains('active')) {
        return; // Already showing a death modal
    }
    
    try {
        const response = await fetch(`${API_BASE}/game/uniques/pending-death`);
        const data = await response.json();
        
        if (data.success && data.has_pending) {
            showUniqueDeathModal(data);
        }
    } catch (error) {
        // Silently fail - not critical
    }
}

function showUniqueDeathModal(data) {
    const modal = document.getElementById('uniqueDeathModal');
    if (!modal) return;
    
    const message = document.getElementById('uniqueDeathMessage');
    const recycleReward = document.getElementById('recycleReward');
    const recycleBtn = document.getElementById('uniqueDeathRecycle');
    const memorializeBtn = document.getElementById('uniqueDeathMemorialize');
    
    if (message) {
        message.textContent = `${data.name} has died. Choose how to handle it:`;
    }
    if (recycleReward) {
        recycleReward.textContent = `${data.recycle_reward.toFixed(0)} cycles`;
    }
    
    // Setup button handlers (remove old ones first)
    if (recycleBtn) {
        recycleBtn.onclick = () => handleUniqueDeathChoice('recycle', data.unique_id, data.cause_of_death);
    }
    if (memorializeBtn) {
        memorializeBtn.onclick = () => handleUniqueDeathChoice('memorialize', data.unique_id, data.cause_of_death);
    }
    
    modal.classList.add('active');
}

async function handleUniqueDeathChoice(choice, uniqueId, causeOfDeath) {
    const modal = document.getElementById('uniqueDeathModal');
    
    try {
        const response = await fetch(`${API_BASE}/game/uniques/death/choice`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                unique_drone_id: uniqueId,
                choice: choice,
                cause_of_death: causeOfDeath || 'unknown'
            })
        });
        const data = await response.json();
        
        if (data.success) {
            if (choice === 'recycle') {
                showStatus(`Recycled Unique drone for ${data.reward.toFixed(0)} cycles`, 'success');
            } else {
                showStatus('Unique drone memorialized', 'success');
            }
            if (modal) modal.classList.remove('active');
            loadDrones();
            loadUniques();
            loadGameState();
        } else {
            showStatus(data.error || 'Failed to process death', 'error');
        }
    } catch (error) {
        showStatus('Failed to process Unique death', 'error');
        console.error('Unique death error:', error);
    }
}

// Crafting Functions
async function loadCrafting() {
    try {
        const response = await fetch(`${API_BASE}/game/crafting`);
        const data = await response.json();
        
        if (data.success) {
            renderCraftingView(data);
        }
    } catch (error) {
        console.error('Failed to load crafting:', error);
    }
}

function renderCraftingView(data) {
    const { queue, recipes, completed, smith_count, smith_level, max_queue } = data;
    
    // Update stats
    document.getElementById('craftingViewStats').textContent = 
        `${smith_count} smiths (Level ${smith_level}) / Queue: ${queue.length}/${max_queue}`;
    
    // Render queue
    const queueEl = document.getElementById('craftingQueue');
    queueEl.innerHTML = '';
    
    if (queue.length === 0) {
        queueEl.innerHTML = '<div class="empty-state">No active crafting</div>';
    } else {
        queue.forEach((craft, idx) => {
            const card = document.createElement('div');
            card.className = 'crafting-queue-item';
            const minutes = Math.floor(craft.time_remaining / 60);
            const seconds = Math.floor(craft.time_remaining % 60);
            card.innerHTML = `
                <div class="crafting-item-info">
                    <div class="crafting-item-name">${craft.recipe_name}</div>
                    <div class="crafting-item-time">Time remaining: ${minutes}:${seconds.toString().padStart(2, '0')}</div>
                </div>
                <div class="crafting-item-progress">
                    <div class="progress-bar">
                        <div class="progress-fill" style="width: ${craft.progress}%"></div>
                    </div>
                    <span class="progress-text">${craft.progress.toFixed(1)}%</span>
                </div>
            `;
            queueEl.appendChild(card);
        });
    }
    
    // Render recipes
    const recipesEl = document.getElementById('recipesGrid');
    recipesEl.innerHTML = '';
    
    const recipeList = Object.values(recipes);
    recipeList.forEach(recipe => {
        const card = document.createElement('div');
        card.className = 'recipe-card';
        const canCraft = queue.length < max_queue && smith_count > 0;
        card.innerHTML = `
            <div class="recipe-card-header">
                <div class="recipe-name">${recipe.name}</div>
                <div class="recipe-type">${recipe.limb_type} (${recipe.size})</div>
            </div>
            <div class="recipe-details">
                <div class="recipe-cost">
                    <span>Cost: ${recipe.bitcoins} bitcoins, ${recipe.silicon} silicon</span>
                </div>
                <div class="recipe-time">
                    <span>Time: ${(recipe.base_duration / 60).toFixed(1)} min</span>
                </div>
                <div class="recipe-tier">
                    <span>Tier: ${recipe.tier}</span>
                </div>
            </div>
            <button class="btn-primary btn-small" ${!canCraft ? 'disabled' : ''} onclick="startCrafting('${recipe.id}')">
                ${canCraft ? 'Craft' : (smith_count === 0 ? 'No Smiths' : 'Queue Full')}
            </button>
        `;
        recipesEl.appendChild(card);
    });
    
    // Render completed items
    const completedEl = document.getElementById('completedItems');
    completedEl.innerHTML = '';
    
    if (completed.length === 0) {
        completedEl.innerHTML = '<div class="empty-state">No completed items</div>';
    } else {
        completed.forEach(item => {
            const card = document.createElement('div');
            card.className = 'completed-item-card';
            card.innerHTML = `
                <div class="completed-item-info">
                    <div class="completed-item-name">${item.name}</div>
                    <div class="completed-item-details">${item.limb_type} (${item.size}) - ${item.tier || 'Basic'}</div>
                    <div class="completed-item-hp">HP: ${item.hp}/${item.max_hp}</div>
                </div>
            `;
            completedEl.appendChild(card);
        });
    }
}

async function startCrafting(recipeId) {
    try {
        const response = await fetch(`${API_BASE}/game/crafting/start`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ recipe_id: recipeId })
        });
        const data = await response.json();
        
        if (data.success) {
            showStatus(data.message, 'success');
            loadCrafting();
            loadGameState();
        } else {
            showStatus(data.error || 'Failed to start crafting', 'error');
        }
    } catch (error) {
        showStatus('Failed to start crafting', 'error');
        console.error('Crafting error:', error);
    }
}

// Capture Functions
async function loadCapture() {
    try {
        const response = await fetch(`${API_BASE}/game/capture`);
        const data = await response.json();
        
        if (data.success) {
            renderCaptureView(data);
        }
    } catch (error) {
        console.error('Failed to load capture:', error);
    }
}

function renderCaptureView(data) {
    const { limb_inventory, status, summary } = data;
    
    // Update stats
    document.getElementById('captureViewStats').textContent = 
        `${limb_inventory.length} limb${limb_inventory.length !== 1 ? 's' : ''} collected`;
    
    // Render capture status
    const mediumCard = document.getElementById('mediumCaptureCard');
    const largeCard = document.getElementById('largeCaptureCard');
    const mediumBadge = document.getElementById('mediumCaptureBadge');
    const largeBadge = document.getElementById('largeCaptureBadge');
    const mediumReqs = document.getElementById('mediumRequirements');
    const largeReqs = document.getElementById('largeRequirements');
    const assembleMediumBtn = document.getElementById('assembleMediumBtn');
    const assembleLargeBtn = document.getElementById('assembleLargeBtn');
    
    // Medium status
    if (status.can_capture_medium) {
        mediumBadge.textContent = 'Ready to Capture';
        mediumBadge.className = 'capture-status-badge ready';
        assembleMediumBtn.disabled = false;
    } else {
        mediumBadge.textContent = 'Cannot Capture';
        mediumBadge.className = 'capture-status-badge';
        assembleMediumBtn.disabled = true;
    }
    
    // Count medium limbs
    const mediumLimbs = {
        head: summary['medium_head'] || 0,
        torso: summary['medium_torso'] || 0,
        arms: summary['medium_arms'] || 0
    };
    mediumReqs.innerHTML = `
        <div class="requirement-item ${mediumLimbs.head >= 1 ? 'met' : ''}">Head: ${mediumLimbs.head}/1</div>
        <div class="requirement-item ${mediumLimbs.torso >= 1 ? 'met' : ''}">Torso: ${mediumLimbs.torso}/1</div>
        <div class="requirement-item ${mediumLimbs.arms >= 1 ? 'met' : ''}">Arms: ${mediumLimbs.arms}/1</div>
    `;
    
    // Large status
    if (status.can_capture_large) {
        largeBadge.textContent = 'Ready to Capture';
        largeBadge.className = 'capture-status-badge ready';
        assembleLargeBtn.disabled = false;
    } else {
        largeBadge.textContent = 'Cannot Capture';
        largeBadge.className = 'capture-status-badge';
        assembleLargeBtn.disabled = true;
    }
    
    // Count large limbs
    const largeLimbs = {
        head: summary['large_head'] || 0,
        torso: summary['large_torso'] || 0,
        arms: summary['large_arms'] || 0,
        legs: summary['large_legs'] || 0
    };
    largeReqs.innerHTML = `
        <div class="requirement-item ${largeLimbs.head >= 1 ? 'met' : ''}">Head: ${largeLimbs.head}/1</div>
        <div class="requirement-item ${largeLimbs.torso >= 1 ? 'met' : ''}">Torso: ${largeLimbs.torso}/1</div>
        <div class="requirement-item ${largeLimbs.arms >= 1 ? 'met' : ''}">Arms: ${largeLimbs.arms}/1</div>
        <div class="requirement-item ${largeLimbs.legs >= 1 ? 'met' : ''}">Legs: ${largeLimbs.legs}/1</div>
    `;
    
    // Setup assemble buttons
    if (assembleMediumBtn) {
        assembleMediumBtn.onclick = () => assembleCapturedDrone('medium');
    }
    if (assembleLargeBtn) {
        assembleLargeBtn.onclick = () => assembleCapturedDrone('large');
    }
    
    // Render limb inventory
    const inventoryGrid = document.getElementById('limbInventoryGrid');
    inventoryGrid.innerHTML = '';
    
    if (limb_inventory.length === 0) {
        inventoryGrid.innerHTML = '<div class="empty-state">No limbs collected yet. Defeat Medium/Large raiders to collect limbs!</div>';
    } else {
        // Group by size and type
        const grouped = {};
        limb_inventory.forEach(limb => {
            const key = `${limb.size}_${limb.limb_type}`;
            if (!grouped[key]) {
                grouped[key] = {
                    size: limb.size,
                    limb_type: limb.limb_type,
                    tier: limb.tier,
                    count: 0
                };
            }
            grouped[key].count++;
        });
        
        Object.values(grouped).forEach(group => {
            const card = document.createElement('div');
            card.className = 'limb-card';
            card.innerHTML = `
                <div class="limb-card-header">
                    <div class="limb-name">${group.limb_type.charAt(0).toUpperCase() + group.limb_type.slice(1)} (${group.size})</div>
                    <div class="limb-count">×${group.count}</div>
                </div>
                <div class="limb-details">
                    <span class="limb-tier">Tier: ${group.tier}</span>
                </div>
            `;
            inventoryGrid.appendChild(card);
        });
    }
}

async function assembleCapturedDrone(size) {
    if (!confirm(`Assemble a captured ${size} drone? This will consume the required limbs.`)) return;
    
    try {
        const response = await fetch(`${API_BASE}/game/capture/assemble`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ size })
        });
        const data = await response.json();
        
        if (data.success) {
            showStatus(data.message, 'success');
            loadCapture();
            loadDrones();
            loadGameState();
        } else {
            showStatus(data.error || 'Failed to assemble drone', 'error');
        }
    } catch (error) {
        showStatus('Failed to assemble captured drone', 'error');
        console.error('Assemble error:', error);
    }
}

// Update status view when active
function updateGame() {
    loadGameState();
    loadBuildings();
    loadEvents();
    updateClock();
    
    // Check for pending Unique deaths (throttled)
    checkPendingUniqueDeath();
    
    // Update active views
    if (document.getElementById('dronesView').classList.contains('active')) {
        loadDrones();
    }
    if (document.getElementById('statusView').classList.contains('active')) {
        loadStatus();
    }
    if (document.getElementById('researchView').classList.contains('active')) {
        loadResearch();
    }
    if (document.getElementById('uniquesView').classList.contains('active')) {
        loadUniques();
    }
    if (document.getElementById('settingsView').classList.contains('active')) {
        loadSettings();
    }
    if (document.getElementById('craftingView').classList.contains('active')) {
        loadCrafting();
    }
    if (document.getElementById('captureView').classList.contains('active')) {
        loadCapture();
    }
    if (document.getElementById('overviewView').classList.contains('active')) {
        updateOverviewStats();
    }
    if (document.getElementById('buildingsView').classList.contains('active')) {
        loadBuildingsView();
    }
    
    // Update loot box pool in overview (always visible)
    const stats = gameState.stats;
    if (stats && stats.loot_box_pool !== undefined) {
        const poolEl = document.getElementById('lootBoxPoolDisplay');
        if (poolEl) {
            poolEl.textContent = `Pool: ${stats.loot_box_pool}`;
        }
    }
}

// Handle window resize for responsive scaling
window.addEventListener('resize', () => {
    // UI automatically scales with CSS, but we can add JS adjustments if needed
});

