"""
CSS styles for the corrosion session manager.
"""

STYLES = '''
<style>
/* Panel scrolling */
.panel-container {
    overflow-y: auto !important;
    overflow-x: hidden !important;
    scrollbar-width: none;
    -ms-overflow-style: none;
}
.panel-container::-webkit-scrollbar {
    display: none;
}

/* Left panel - responsive */
.left-panel {
    width: 280px;
    min-width: 220px;
    flex-shrink: 0;
    padding-right: 16px;
}

/* Right panel - responsive */
.right-panel {
    width: 320px;
    min-width: 260px;
    flex-shrink: 0;
    padding-left: 16px;
}

/* Main container - responsive */
.main-container {
    max-width: 2200px;
    padding-left: 80px;
    padding-right: 80px;
}

/* For 1920px and below */
@media (max-width: 1920px) {
    .left-panel {
        width: 240px;
        min-width: 200px;
    }
    .right-panel {
        width: 280px;
        min-width: 220px;
    }
    .main-container {
        padding-left: 40px;
        padding-right: 40px;
    }
}

/* For 1600px and below */
@media (max-width: 1600px) {
    .left-panel {
        width: 250px;
        min-width: 250px;
    }
    .right-panel {
        width: 250px;
        min-width: 250px;
    }
    .main-container {
        padding-left: 24px;
        padding-right: 24px;
    }
}

/* For 1366px and below */
@media (max-width: 1366px) {
    .left-panel {
        width: 200px;
        min-width: 180px;
    }
    .right-panel {
        width: 240px;
        min-width: 200px;
    }
    .main-container {
        padding-left: 16px;
        padding-right: 16px;
    }
}

/* Session rows */
.session-row {
    transition: all 0.15s ease;
}
.session-row:hover {
    background-color: #f8fafc;
}
.session-row.selected {
    background-color: #eff6ff !important;
    border-color: #3b82f6 !important;
}

/* Tab buttons */
.tab-btn {
    transition: all 0.2s ease;
}
.tab-btn.active {
    background-color: white !important;
    box-shadow: 0 1px 3px rgba(0,0,0,0.1);
}

/* Sub-session rows (batch items) */
.sub-session-row {
    transition: all 0.15s ease;
    border-left: 2px solid #e5e7eb;
    border-radius: 0 !important;
}
.sub-session-row:hover {
    background-color: #f8fafc;
}
.sub-session-row.selected {
    background-color: #eff6ff !important;
    border-left-color: #3b82f6 !important;
}

/* Expand button animation */
.expand-btn {
    transition: transform 0.2s ease;
}
.expand-btn.expanded {
    transform: rotate(90deg);
}

/* Skeleton loading animation */
@keyframes pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.5; }
}
.animate-pulse {
    animation: pulse 1.5s ease-in-out infinite;
}

/* Skeleton base styles */
.skeleton {
    background: linear-gradient(90deg, #f0f0f0 25%, #e0e0e0 50%, #f0f0f0 75%);
    background-size: 200% 100%;
    animation: shimmer 1.5s infinite;
    border-radius: 4px;
}

@keyframes shimmer {
    0% { background-position: 200% 0; }
    100% { background-position: -200% 0; }
}
</style>
'''