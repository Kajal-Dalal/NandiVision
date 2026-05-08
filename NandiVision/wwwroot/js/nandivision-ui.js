/**
 * NandiVision AI - Advanced UI/UX JavaScript
 * Enhanced user interface interactions and animations
 */

class NandiVisionUI {
    constructor() {
        this.init();
    }

    init() {
        this.setupEventListeners();
        this.initializeAnimations();
        this.setupAccessibility();
        this.initializeTooltips();
        this.setupImageUpload();
        this.initializeProgressBars();
        this.setupNavbarEffects();
        this.initializeLazyLoading();
        this.initializeThemeToggle();
        this.initializePWA();
    }

    setupEventListeners() {
        document.addEventListener('DOMContentLoaded', () => {
            this.animateOnScroll();
            this.setupSmoothScrolling();
            this.initializeCounters();
        });

        window.addEventListener('scroll', () => {
            this.handleNavbarScroll();
            this.animateOnScroll();
        });

        window.addEventListener('resize', () => {
            this.handleResize();
        });
    }

    // ===== Animation System =====
    initializeAnimations() {
        // Add animation classes to elements as they come into view
        const observerOptions = {
            threshold: 0.1,
            rootMargin: '0px 0px -50px 0px'
        };

        const observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    const element = entry.target;
                    const animationType = element.dataset.animation || 'fade-in';
                    const delay = element.dataset.delay || 0;
                    
                    setTimeout(() => {
                        element.classList.add(animationType);
                        element.classList.add('animated');
                    }, delay);
                    
                    observer.unobserve(element);
                }
            });
        }, observerOptions);

        // Observe all elements with animation data attributes
        document.querySelectorAll('[data-animation]').forEach(el => {
            observer.observe(el);
        });
    }

    animateOnScroll() {
        const elements = document.querySelectorAll('.animate-on-scroll');
        elements.forEach(element => {
            const elementTop = element.getBoundingClientRect().top;
            const elementVisible = 150;
            
            if (elementTop < window.innerHeight - elementVisible) {
                element.classList.add('animated');
            }
        });
    }

    // ===== Image Upload Enhancements =====
    setupImageUpload() {
        const uploadZones = document.querySelectorAll('.image-upload-zone');
        
        uploadZones.forEach(zone => {
            const fileInput = zone.querySelector('input[type="file"]');
            
            // Drag and drop functionality
            zone.addEventListener('dragover', (e) => {
                e.preventDefault();
                zone.classList.add('dragover');
            });
            
            zone.addEventListener('dragleave', () => {
                zone.classList.remove('dragover');
            });
            
            zone.addEventListener('drop', (e) => {
                e.preventDefault();
                zone.classList.remove('dragover');
                
                const files = e.dataTransfer.files;
                if (files.length > 0 && fileInput) {
                    fileInput.files = files;
                    this.handleFileSelection(fileInput, files[0]);
                }
            });
            
            // Click to upload
            zone.addEventListener('click', () => {
                if (fileInput) fileInput.click();
            });
            
            // File input change
            if (fileInput) {
                fileInput.addEventListener('change', (e) => {
                    if (e.target.files.length > 0) {
                        this.handleFileSelection(fileInput, e.target.files[0]);
                    }
                });
            }
        });
    }

    handleFileSelection(input, file) {
        // Validate file
        if (!this.validateFile(file)) return;
        
        // Show preview
        this.showImagePreview(file, input.closest('.image-upload-container'));
        
        // Show upload progress
        this.showUploadProgress();
    }

    validateFile(file) {
        const allowedTypes = ['image/jpeg', 'image/jpg', 'image/png'];
        const maxSize = 5 * 1024 * 1024; // 5MB
        
        if (!allowedTypes.includes(file.type)) {
            this.showNotification('Please select a valid image file (JPG, JPEG, PNG)', 'error');
            return false;
        }
        
        if (file.size > maxSize) {
            this.showNotification('File size must be less than 5MB', 'error');
            return false;
        }
        
        return true;
    }

    showImagePreview(file, container) {
        const reader = new FileReader();
        reader.onload = (e) => {
            const previewContainer = container.querySelector('.image-preview-container') || 
                                   this.createPreviewContainer(container);
            
            const img = previewContainer.querySelector('img') || document.createElement('img');
            img.src = e.target.result;
            img.className = 'image-preview';
            img.alt = 'Preview';
            
            if (!previewContainer.contains(img)) {
                previewContainer.appendChild(img);
            }
            
            // Add remove button
            this.addRemoveButton(previewContainer, container);
            
            // Animate preview appearance
            previewContainer.classList.add('fade-in');
        };
        reader.readAsDataURL(file);
    }

    createPreviewContainer(container) {
        const previewContainer = document.createElement('div');
        previewContainer.className = 'image-preview-container mt-3';
        container.appendChild(previewContainer);
        return previewContainer;
    }

    addRemoveButton(previewContainer, uploadContainer) {
        let removeBtn = previewContainer.querySelector('.btn-remove');
        if (!removeBtn) {
            removeBtn = document.createElement('button');
            removeBtn.className = 'btn btn-danger btn-sm btn-remove position-absolute top-0 end-0 m-2';
            removeBtn.innerHTML = '<i class="fas fa-times"></i>';
            removeBtn.type = 'button';
            
            removeBtn.addEventListener('click', () => {
                previewContainer.remove();
                const fileInput = uploadContainer.querySelector('input[type="file"]');
                if (fileInput) fileInput.value = '';
            });
            
            previewContainer.style.position = 'relative';
            previewContainer.appendChild(removeBtn);
        }
    }

    showUploadProgress() {
        // Simulate upload progress
        const progressContainer = document.createElement('div');
        progressContainer.className = 'upload-progress mt-3';
        progressContainer.innerHTML = `
            <div class="d-flex justify-content-between align-items-center mb-2">
                <span>Uploading...</span>
                <span class="progress-percentage">0%</span>
            </div>
            <div class="progress">
                <div class="progress-bar" role="progressbar" style="width: 0%"></div>
            </div>
        `;
        
        // Add to upload container
        const uploadContainer = document.querySelector('.image-upload-container');
        if (uploadContainer) {
            uploadContainer.appendChild(progressContainer);
            
            // Animate progress
            this.animateProgress(progressContainer);
        }
    }

    animateProgress(container) {
        const progressBar = container.querySelector('.progress-bar');
        const percentage = container.querySelector('.progress-percentage');
        let progress = 0;
        
        const interval = setInterval(() => {
            progress += Math.random() * 15;
            if (progress > 100) progress = 100;
            
            progressBar.style.width = progress + '%';
            percentage.textContent = Math.round(progress) + '%';
            
            if (progress >= 100) {
                clearInterval(interval);
                setTimeout(() => {
                    container.classList.add('fade-out');
                    setTimeout(() => container.remove(), 300);
                }, 1000);
            }
        }, 200);
    }

    // ===== Notification System =====
    showNotification(message, type = 'info', duration = 5000) {
        const notification = document.createElement('div');
        notification.className = `alert alert-${type} alert-dismissible fade show notification-toast`;
        notification.innerHTML = `
            <i class="fas fa-${this.getNotificationIcon(type)} me-2"></i>
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `;
        
        // Add to notification container
        let container = document.querySelector('.notification-container');
        if (!container) {
            container = document.createElement('div');
            container.className = 'notification-container position-fixed top-0 end-0 p-3';
            container.style.zIndex = '1060';
            document.body.appendChild(container);
        }
        
        container.appendChild(notification);
        
        // Auto-remove after duration
        setTimeout(() => {
            notification.classList.remove('show');
            setTimeout(() => notification.remove(), 150);
        }, duration);
    }

    getNotificationIcon(type) {
        const icons = {
            'success': 'check-circle',
            'error': 'exclamation-circle',
            'warning': 'exclamation-triangle',
            'info': 'info-circle'
        };
        return icons[type] || 'info-circle';
    }

    // ===== Counter Animations =====
    initializeCounters() {
        const counters = document.querySelectorAll('.counter');
        
        counters.forEach(counter => {
            const target = parseInt(counter.dataset.target || counter.textContent);
            const duration = parseInt(counter.dataset.duration || 2000);
            const increment = target / (duration / 16);
            let current = 0;
            
            const updateCounter = () => {
                current += increment;
                if (current < target) {
                    counter.textContent = Math.floor(current);
                    requestAnimationFrame(updateCounter);
                } else {
                    counter.textContent = target;
                }
            };
            
            // Start animation when element is visible
            const observer = new IntersectionObserver((entries) => {
                entries.forEach(entry => {
                    if (entry.isIntersecting) {
                        updateCounter();
                        observer.unobserve(entry.target);
                    }
                });
            });
            
            observer.observe(counter);
        });
    }

    // ===== Progress Bar Animations =====
    initializeProgressBars() {
        const progressBars = document.querySelectorAll('.progress-bar[data-width]');
        
        const observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    const bar = entry.target;
                    const width = bar.dataset.width;
                    
                    setTimeout(() => {
                        bar.style.width = width + '%';
                    }, 200);
                    
                    observer.unobserve(bar);
                }
            });
        });
        
        progressBars.forEach(bar => observer.observe(bar));
    }

    // ===== Navbar Effects =====
    setupNavbarEffects() {
        const navbar = document.querySelector('.navbar');
        if (!navbar) return;
        
        // Add scroll effect class
        this.handleNavbarScroll();
    }

    handleNavbarScroll() {
        const navbar = document.querySelector('.navbar');
        if (!navbar) return;
        
        if (window.scrollY > 50) {
            navbar.classList.add('navbar-scrolled');
        } else {
            navbar.classList.remove('navbar-scrolled');
        }
    }

    // ===== Smooth Scrolling =====
    setupSmoothScrolling() {
        document.querySelectorAll('a[href^="#"]').forEach(anchor => {
            anchor.addEventListener('click', function (e) {
                e.preventDefault();
                const target = document.querySelector(this.getAttribute('href'));
                if (target) {
                    target.scrollIntoView({
                        behavior: 'smooth',
                        block: 'start'
                    });
                }
            });
        });
    }

    // ===== Accessibility Enhancements =====
    setupAccessibility() {
        // Add focus indicators
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Tab') {
                document.body.classList.add('keyboard-navigation');
            }
        });
        
        document.addEventListener('mousedown', () => {
            document.body.classList.remove('keyboard-navigation');
        });
        
        // Skip to main content link
        this.addSkipLink();
        
        // Announce dynamic content changes
        this.setupAriaLiveRegions();
    }

    addSkipLink() {
        const skipLink = document.createElement('a');
        skipLink.href = '#main-content';
        skipLink.className = 'skip-link sr-only';
        skipLink.textContent = 'Skip to main content';
        skipLink.addEventListener('focus', () => {
            skipLink.classList.remove('sr-only');
        });
        skipLink.addEventListener('blur', () => {
            skipLink.classList.add('sr-only');
        });
        
        document.body.insertBefore(skipLink, document.body.firstChild);
    }

    setupAriaLiveRegions() {
        // Create live region for announcements
        const liveRegion = document.createElement('div');
        liveRegion.setAttribute('aria-live', 'polite');
        liveRegion.setAttribute('aria-atomic', 'true');
        liveRegion.className = 'sr-only';
        liveRegion.id = 'live-region';
        document.body.appendChild(liveRegion);
    }

    announceToScreenReader(message) {
        const liveRegion = document.getElementById('live-region');
        if (liveRegion) {
            liveRegion.textContent = message;
            setTimeout(() => {
                liveRegion.textContent = '';
            }, 1000);
        }
    }

    // ===== Tooltip Initialization =====
    initializeTooltips() {
        // Initialize Bootstrap tooltips
        const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
        tooltipTriggerList.map(function (tooltipTriggerEl) {
            return new bootstrap.Tooltip(tooltipTriggerEl);
        });
    }

    // ===== Lazy Loading =====
    initializeLazyLoading() {
        const images = document.querySelectorAll('img[data-src]');
        
        const imageObserver = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    const img = entry.target;
                    img.src = img.dataset.src;
                    img.classList.remove('lazy');
                    imageObserver.unobserve(img);
                }
            });
        });
        
        images.forEach(img => {
            img.classList.add('lazy');
            imageObserver.observe(img);
        });
    }

    // ===== Responsive Utilities =====
    handleResize() {
        // Adjust UI elements based on screen size
        this.adjustMobileUI();
        this.updateChartSizes();
    }

    adjustMobileUI() {
        const isMobile = window.innerWidth < 768;
        const cards = document.querySelectorAll('.card');
        
        cards.forEach(card => {
            if (isMobile) {
                card.classList.add('mobile-optimized');
            } else {
                card.classList.remove('mobile-optimized');
            }
        });
    }

    updateChartSizes() {
        // Trigger chart resize if Chart.js is available
        if (window.Chart) {
            Object.values(Chart.instances).forEach(chart => {
                chart.resize();
            });
        }
    }

    // ===== Theme Management =====
    initializeThemeToggle() {
        const themeToggle = document.querySelector('.theme-toggle');
        if (!themeToggle) return;
        
        const currentTheme = localStorage.getItem('theme') || 
                           (window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
        
        this.setTheme(currentTheme);
        this.updateThemeIcon(currentTheme);
        
        themeToggle.addEventListener('click', () => {
            const currentTheme = document.documentElement.getAttribute('data-theme') || 'light';
            const newTheme = currentTheme === 'light' ? 'dark' : 'light';
            
            this.setTheme(newTheme);
            this.updateThemeIcon(newTheme);
            localStorage.setItem('theme', newTheme);
            
            this.announceToScreenReader(`Switched to ${newTheme} theme`);
        });
        
        // Listen for system theme changes
        window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', (e) => {
            if (!localStorage.getItem('theme')) {
                const systemTheme = e.matches ? 'dark' : 'light';
                this.setTheme(systemTheme);
                this.updateThemeIcon(systemTheme);
            }
        });
    }
    
    setTheme(theme) {
        document.documentElement.setAttribute('data-theme', theme);
        
        // Update meta theme-color for mobile browsers
        const metaThemeColor = document.querySelector('meta[name="theme-color"]');
        if (metaThemeColor) {
            metaThemeColor.setAttribute('content', theme === 'dark' ? '#1a1a1a' : '#007bff');
        }
    }
    
    updateThemeIcon(theme) {
        const themeToggle = document.querySelector('.theme-toggle i');
        if (themeToggle) {
            themeToggle.className = theme === 'light' ? 'fas fa-moon' : 'fas fa-sun';
        }
    }

    // ===== PWA Functionality =====
    initializePWA() {
        // Register service worker
        if ('serviceWorker' in navigator) {
            navigator.serviceWorker.register('/sw.js')
                .then(registration => {
                    console.log('ServiceWorker registered successfully');
                    
                    // Check for updates
                    registration.addEventListener('updatefound', () => {
                        const newWorker = registration.installing;
                        newWorker.addEventListener('statechange', () => {
                            if (newWorker.state === 'installed' && navigator.serviceWorker.controller) {
                                this.showUpdateAvailable(newWorker);
                            }
                        });
                    });
                })
                .catch(error => {
                    console.log('ServiceWorker registration failed:', error);
                });
        }
        
        // Handle install prompt
        window.addEventListener('beforeinstallprompt', (e) => {
            e.preventDefault();
            this.deferredPrompt = e;
            this.showInstallPrompt();
        });
        
        // Handle app installed
        window.addEventListener('appinstalled', () => {
            this.hideInstallPrompt();
            this.showNotification('NandiVision AI installed successfully!', 'success');
        });
        
        // Handle online/offline status
        window.addEventListener('online', () => {
            this.showNotification('You are back online!', 'success');
            this.syncOfflineData();
        });
        
        window.addEventListener('offline', () => {
            this.showNotification('You are now offline. Some features may be limited.', 'warning');
        });
    }
    
    showUpdateAvailable(newWorker) {
        const updateBanner = document.createElement('div');
        updateBanner.className = 'alert alert-info alert-dismissible fade show position-fixed bottom-0 start-50 translate-middle-x';
        updateBanner.style.zIndex = '1060';
        updateBanner.innerHTML = `
            <i class="fas fa-download me-2"></i>
            A new version is available!
            <button type="button" class="btn btn-sm btn-outline-info ms-2" onclick="window.nandiUI.updateApp()">
                Update Now
            </button>
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `;
        
        document.body.appendChild(updateBanner);
        this.newWorker = newWorker;
    }
    
    updateApp() {
        if (this.newWorker) {
            this.newWorker.postMessage({ type: 'SKIP_WAITING' });
            window.location.reload();
        }
    }
    
    showInstallPrompt() {
        // Only show on mobile devices
        if (window.innerWidth <= 768) {
            const installBanner = document.createElement('div');
            installBanner.id = 'install-banner';
            installBanner.className = 'alert alert-primary alert-dismissible fade show position-fixed bottom-0 start-50 translate-middle-x';
            installBanner.style.zIndex = '1060';
            installBanner.innerHTML = `
                <i class="fas fa-mobile-alt me-2"></i>
                Install NandiVision AI for a better experience!
                <button type="button" class="btn btn-sm btn-outline-primary ms-2" onclick="window.nandiUI.installApp()">
                    Install
                </button>
                <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
            `;
            
            document.body.appendChild(installBanner);
        }
    }
    
    async installApp() {
        if (this.deferredPrompt) {
            this.deferredPrompt.prompt();
            const { outcome } = await this.deferredPrompt.userChoice;
            
            if (outcome === 'accepted') {
                console.log('User accepted the install prompt');
            }
            
            this.deferredPrompt = null;
        }
    }
    
    hideInstallPrompt() {
        const installBanner = document.getElementById('install-banner');
        if (installBanner) {
            installBanner.remove();
        }
    }
    
    syncOfflineData() {
        // Sync any offline data when back online
        if ('serviceWorker' in navigator && 'sync' in window.ServiceWorkerRegistration.prototype) {
            navigator.serviceWorker.ready.then(registration => {
                return registration.sync.register('background-sync-upload');
            });
        }
    }

    // ===== Enhanced Performance Monitoring =====
    initializePerformanceMonitoring() {
        // Monitor Core Web Vitals
        if ('web-vital' in window) {
            import('https://unpkg.com/web-vitals@3/dist/web-vitals.js').then(({ getCLS, getFID, getFCP, getLCP, getTTFB }) => {
                getCLS(console.log);
                getFID(console.log);
                getFCP(console.log);
                getLCP(console.log);
                getTTFB(console.log);
            });
        }
        
        // Monitor long tasks
        if ('PerformanceObserver' in window) {
            const observer = new PerformanceObserver((list) => {
                for (const entry of list.getEntries()) {
                    if (entry.duration > 50) {
                        console.warn('Long task detected:', entry);
                    }
                }
            });
            
            observer.observe({ entryTypes: ['longtask'] });
        }
    }
    debounce(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                clearTimeout(timeout);
                func(...args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    }

    throttle(func, limit) {
        let inThrottle;
        return function() {
            const args = arguments;
            const context = this;
            if (!inThrottle) {
                func.apply(context, args);
                inThrottle = true;
                setTimeout(() => inThrottle = false, limit);
            }
        };
    }

    // ===== Public API =====
    static getInstance() {
        if (!NandiVisionUI.instance) {
            NandiVisionUI.instance = new NandiVisionUI();
        }
        return NandiVisionUI.instance;
    }
}

// Initialize UI when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    window.nandiUI = NandiVisionUI.getInstance();
});

// Export for module systems
if (typeof module !== 'undefined' && module.exports) {
    module.exports = NandiVisionUI;
}