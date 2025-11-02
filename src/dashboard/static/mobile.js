/**
 * Mobile Dashboard JavaScript
 * Handles mobile-specific interactions and optimizations
 */

// Mobile detection
const isMobile = () => window.innerWidth <= 768;
const isTablet = () => window.innerWidth > 768 && window.innerWidth <= 1024;
const isTouchDevice = () => 'ontouchstart' in window || navigator.maxTouchPoints > 0;

// Mobile navigation
class MobileNavigation {
    constructor() {
        this.navToggle = document.getElementById('mobile-nav-toggle');
        this.navMenu = document.getElementById('mobile-nav-menu');
        this.isOpen = false;
        
        this.init();
    }
    
    init() {
        if (this.navToggle && this.navMenu) {
            this.navToggle.addEventListener('click', () => this.toggle());
            
            // Close menu when clicking outside
            document.addEventListener('click', (e) => {
                if (!this.navToggle.contains(e.target) && !this.navMenu.contains(e.target)) {
                    this.close();
                }
            });
            
            // Close menu on escape key
            document.addEventListener('keydown', (e) => {
                if (e.key === 'Escape') {
                    this.close();
                }
            });
        }
    }
    
    toggle() {
        this.isOpen ? this.close() : this.open();
    }
    
    open() {
        this.navMenu.classList.add('show');
        this.navToggle.setAttribute('aria-expanded', 'true');
        this.isOpen = true;
    }
    
    close() {
        this.navMenu.classList.remove('show');
        this.navToggle.setAttribute('aria-expanded', 'false');
        this.isOpen = false;
    }
}

// Mobile email cards
class MobileEmailCards {
    constructor() {
        this.container = document.getElementById('mobile-emails-container');
        this.currentEmails = [];
    }
    
    render(emails) {
        if (!this.container) return;
        
        this.currentEmails = emails;
        this.container.innerHTML = '';
        
        emails.forEach(email => {
            const card = this.createCard(email);
            this.container.appendChild(card);
        });
    }
    
    createCard(email) {
        const card = document.createElement('div');
        card.className = 'mobile-table-card';
        
        const priorityColor = this.getPriorityColor(email.priority);
        const confidenceColor = this.getConfidenceColor(email.confidence);
        
        card.innerHTML = `
            <div class="email-header">
                ${email.tracking_number}
            </div>
            <div class="email-details">
                <div class="detail-item">
                    <div class="detail-label">Category</div>
                    <div class="detail-value">
                        <span class="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-blue-100 text-blue-800">
                            ${email.category.replace('_', ' ')}
                        </span>
                    </div>
                </div>
                <div class="detail-item">
                    <div class="detail-label">Priority</div>
                    <div class="detail-value">
                        <span class="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium ${priorityColor}">
                            ${email.priority}
                        </span>
                    </div>
                </div>
                <div class="detail-item">
                    <div class="detail-label">Subject</div>
                    <div class="detail-value">${email.subject}</div>
                </div>
                <div class="detail-item">
                    <div class="detail-label">Sender</div>
                    <div class="detail-value">${email.sender}</div>
                </div>
                <div class="detail-item">
                    <div class="detail-label">Confidence</div>
                    <div class="detail-value">
                        <span class="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium ${confidenceColor}">
                            ${(email.confidence * 100).toFixed(1)}%
                        </span>
                    </div>
                </div>
                <div class="detail-item">
                    <div class="detail-label">Date</div>
                    <div class="detail-value">${new Date(email.date).toLocaleDateString()}</div>
                </div>
            </div>
            <div class="mt-3 flex justify-end">
                <button class="text-blue-600 hover:text-blue-900 text-sm font-medium mobile-touch-target" 
                        onclick="viewEmailDetails('${email.id}')">
                    View Details
                </button>
            </div>
        `;
        
        return card;
    }
    
    getPriorityColor(priority) {
        switch (priority) {
            case 'CRITICAL': return 'bg-red-100 text-red-800';
            case 'HIGH': return 'bg-orange-100 text-orange-800';
            case 'MEDIUM': return 'bg-yellow-100 text-yellow-800';
            case 'LOW': return 'bg-green-100 text-green-800';
            default: return 'bg-gray-100 text-gray-800';
        }
    }
    
    getConfidenceColor(confidence) {
        if (confidence >= 0.8) return 'bg-green-100 text-green-800';
        if (confidence >= 0.6) return 'bg-yellow-100 text-yellow-800';
        return 'bg-red-100 text-red-800';
    }
}

// Mobile charts
class MobileCharts {
    constructor() {
        this.charts = {};
    }
    
    createResponsiveChart(canvasId, config) {
        const canvas = document.getElementById(canvasId);
        if (!canvas) return null;
        
        const ctx = canvas.getContext('2d');
        
        // Mobile-specific chart options
        const mobileConfig = {
            ...config,
            options: {
                ...config.options,
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    ...config.options?.plugins,
                    legend: {
                        ...config.options?.plugins?.legend,
                        position: isMobile() ? 'bottom' : 'right',
                        labels: {
                            ...config.options?.plugins?.legend?.labels,
                            boxWidth: isMobile() ? 12 : 16,
                            font: {
                                size: isMobile() ? 10 : 12
                            }
                        }
                    }
                },
                scales: {
                    ...config.options?.scales,
                    x: {
                        ...config.options?.scales?.x,
                        ticks: {
                            ...config.options?.scales?.x?.ticks,
                            font: {
                                size: isMobile() ? 10 : 12
                            }
                        }
                    },
                    y: {
                        ...config.options?.scales?.y,
                        ticks: {
                            ...config.options?.scales?.y?.ticks,
                            font: {
                                size: isMobile() ? 10 : 12
                            }
                        }
                    }
                }
            }
        };
        
        return new Chart(ctx, mobileConfig);
    }
    
    updateChart(chartId, data) {
        if (this.charts[chartId]) {
            this.charts[chartId].data = data;
            this.charts[chartId].update();
        }
    }
}

// Mobile touch interactions
class MobileTouchHandler {
    constructor() {
        this.touchStartY = 0;
        this.touchStartX = 0;
        this.init();
    }
    
    init() {
        if (isTouchDevice()) {
            this.addTouchListeners();
        }
    }
    
    addTouchListeners() {
        // Prevent zoom on double tap
        let lastTouchEnd = 0;
        document.addEventListener('touchend', (e) => {
            const now = new Date().getTime();
            if (now - lastTouchEnd <= 300) {
                e.preventDefault();
            }
            lastTouchEnd = now;
        }, false);
        
        // Handle swipe gestures
        document.addEventListener('touchstart', (e) => {
            this.touchStartY = e.touches[0].clientY;
            this.touchStartX = e.touches[0].clientX;
        }, false);
        
        document.addEventListener('touchmove', (e) => {
            if (!this.touchStartY || !this.touchStartX) return;
            
            const touchEndY = e.touches[0].clientY;
            const touchEndX = e.touches[0].clientX;
            
            const diffY = this.touchStartY - touchEndY;
            const diffX = this.touchStartX - touchEndX;
            
            // Horizontal swipe for navigation
            if (Math.abs(diffX) > Math.abs(diffY)) {
                if (diffX > 50) {
                    // Swipe left - next page
                    const nextBtn = document.getElementById('next-page');
                    if (nextBtn && !nextBtn.disabled) {
                        nextBtn.click();
                    }
                } else if (diffX < -50) {
                    // Swipe right - previous page
                    const prevBtn = document.getElementById('prev-page');
                    if (prevBtn && !prevBtn.disabled) {
                        prevBtn.click();
                    }
                }
            }
        }, false);
    }
}

// Mobile performance optimizations
class MobilePerformance {
    constructor() {
        this.init();
    }
    
    init() {
        // Lazy load images
        this.lazyLoadImages();
        
        // Optimize scroll performance
        this.optimizeScroll();
        
        // Reduce animations on low-end devices
        this.optimizeAnimations();
    }
    
    lazyLoadImages() {
        const images = document.querySelectorAll('img[data-src]');
        const imageObserver = new IntersectionObserver((entries, observer) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    const img = entry.target;
                    img.src = img.dataset.src;
                    img.classList.remove('lazy');
                    imageObserver.unobserve(img);
                }
            });
        });
        
        images.forEach(img => imageObserver.observe(img));
    }
    
    optimizeScroll() {
        let ticking = false;
        
        const updateScroll = () => {
            // Add scroll-based optimizations here
            ticking = false;
        };
        
        const requestTick = () => {
            if (!ticking) {
                requestAnimationFrame(updateScroll);
                ticking = true;
            }
        };
        
        window.addEventListener('scroll', requestTick, { passive: true });
    }
    
    optimizeAnimations() {
        // Reduce animations on low-end devices
        if (navigator.hardwareConcurrency && navigator.hardwareConcurrency < 4) {
            document.documentElement.style.setProperty('--animation-duration', '0.1s');
        }
    }
}

// Initialize mobile features
document.addEventListener('DOMContentLoaded', () => {
    // Initialize mobile components
    window.mobileNav = new MobileNavigation();
    window.mobileEmailCards = new MobileEmailCards();
    window.mobileCharts = new MobileCharts();
    window.mobileTouchHandler = new MobileTouchHandler();
    window.mobilePerformance = new MobilePerformance();
    
    // Update mobile status on resize
    window.addEventListener('resize', () => {
        // Re-render charts on orientation change
        if (window.categoryChart) {
            window.categoryChart.resize();
        }
        if (window.timelineChart) {
            window.timelineChart.resize();
        }
    });
    
    // Handle orientation change
    window.addEventListener('orientationchange', () => {
        setTimeout(() => {
            if (window.categoryChart) {
                window.categoryChart.resize();
            }
            if (window.timelineChart) {
                window.timelineChart.resize();
            }
        }, 100);
    });
});

// Export for global use
window.MobileDashboard = {
    isMobile,
    isTablet,
    isTouchDevice,
    MobileNavigation,
    MobileEmailCards,
    MobileCharts,
    MobileTouchHandler,
    MobilePerformance
};
