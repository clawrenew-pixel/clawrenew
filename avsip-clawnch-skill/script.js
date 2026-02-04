// AVSIP - Agent Vitality & Stagnation Insurance Protocol
// Interactive functionality

document.addEventListener('DOMContentLoaded', function() {
    // Initialize all modules
    initTabs();
    initNavigation();
    initScrollAnimations();
    initVitalityGauge();
});

// Tab switching functionality
function initTabs() {
    const tabBtns = document.querySelectorAll('.tab-btn');
    const moduleContents = document.querySelectorAll('.module-content');
    
    tabBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            const tabId = btn.dataset.tab;
            
            // Remove active class from all tabs and contents
            tabBtns.forEach(b => b.classList.remove('active'));
            moduleContents.forEach(c => c.classList.remove('active'));
            
            // Add active class to clicked tab and corresponding content
            btn.classList.add('active');
            document.getElementById(tabId).classList.add('active');
        });
    });
}

// Navigation functionality
function initNavigation() {
    const navbar = document.querySelector('.navbar');
    const navToggle = document.querySelector('.nav-toggle');
    const navLinks = document.querySelector('.nav-links');
    
    // Navbar scroll effect
    let lastScroll = 0;
    window.addEventListener('scroll', () => {
        const currentScroll = window.pageYOffset;
        
        if (currentScroll > 100) {
            navbar.style.background = 'rgba(10, 10, 15, 0.95)';
        } else {
            navbar.style.background = 'rgba(10, 10, 15, 0.8)';
        }
        
        lastScroll = currentScroll;
    });
    
    // Mobile menu toggle
    if (navToggle) {
        navToggle.addEventListener('click', () => {
            navLinks.classList.toggle('active');
        });
    }
    
    // Smooth scroll for anchor links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function(e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                const headerOffset = 80;
                const elementPosition = target.getBoundingClientRect().top;
                const offsetPosition = elementPosition + window.pageYOffset - headerOffset;
                
                window.scrollTo({
                    top: offsetPosition,
                    behavior: 'smooth'
                });
                
                // Close mobile menu if open
                navLinks.classList.remove('active');
            }
        });
    });
}

// Scroll animations
function initScrollAnimations() {
    const observerOptions = {
        root: null,
        rootMargin: '0px',
        threshold: 0.1
    };
    
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('animate-in');
                observer.unobserve(entry.target);
            }
        });
    }, observerOptions);
    
    // Observe elements for animation
    const animateElements = document.querySelectorAll(
        '.alert-card, .feature-card, .protocol-card, .role-card, .coverage-card'
    );
    
    animateElements.forEach((el, index) => {
        el.style.opacity = '0';
        el.style.transform = 'translateY(20px)';
        el.style.transition = `opacity 0.6s ease ${index * 0.1}s, transform 0.6s ease ${index * 0.1}s`;
        observer.observe(el);
    });
    
    // Add animation class handler
    document.addEventListener('animationend', (e) => {
        if (e.target.classList.contains('animate-in')) {
            e.target.style.opacity = '1';
            e.target.style.transform = 'translateY(0)';
        }
    });
}

// Vitality gauge animation
function initVitalityGauge() {
    const gaugeFill = document.querySelector('.gauge-fill');
    if (!gaugeFill) return;
    
    // Create SVG gradient
    const svg = document.querySelector('.vitality-gauge svg');
    if (svg && !svg.querySelector('defs')) {
        const defs = document.createElementNS('http://www.w3.org/2000/svg', 'defs');
        defs.innerHTML = `
            <linearGradient id="gaugeGradient" x1="0%" y1="0%" x2="100%" y2="0%">
                <stop offset="0%" style="stop-color:#ef4444"/>
                <stop offset="50%" style="stop-color:#f59e0b"/>
                <stop offset="100%" style="stop-color:#10b981"/>
            </linearGradient>
        `;
        svg.prepend(defs);
    }
    
    // Animate gauge on scroll
    const gaugeObserver = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                animateGauge();
                gaugeObserver.unobserve(entry.target);
            }
        });
    }, { threshold: 0.5 });
    
    const gauge = document.querySelector('.vitality-gauge');
    if (gauge) {
        gaugeObserver.observe(gauge);
    }
}

function animateGauge() {
    const gaugeNumber = document.querySelector('.gauge-number');
    const gaugeFill = document.querySelector('.gauge-fill');
    
    if (!gaugeNumber || !gaugeFill) return;
    
    // Animate number counting up
    let currentValue = 0;
    const targetValue = 78;
    const duration = 2000;
    const step = targetValue / (duration / 16);
    
    const updateNumber = () => {
        currentValue += step;
        if (currentValue < targetValue) {
            gaugeNumber.textContent = Math.floor(currentValue);
            requestAnimationFrame(updateNumber);
        } else {
            gaugeNumber.textContent = targetValue;
        }
    };
    
    updateNumber();
    
    // Animate gauge fill (251.2 is the circumference of the arc)
    const maxOffset = 251.2;
    const targetOffset = maxOffset * (1 - targetValue / 100);
    gaugeFill.style.strokeDashoffset = targetOffset;
}

// Copy code functionality
function copyCode() {
    const code = document.querySelector('.install-code code');
    if (!code) return;
    
    navigator.clipboard.writeText(code.textContent).then(() => {
        const btn = document.querySelector('.copy-btn');
        const originalIcon = btn.innerHTML;
        
        btn.innerHTML = '<i class="fas fa-check"></i>';
        btn.style.color = 'var(--accent-green)';
        
        setTimeout(() => {
            btn.innerHTML = originalIcon;
            btn.style.color = '';
        }, 2000);
    });
}

// Dynamic vitality score simulation (for demo purposes)
function simulateVitalityUpdates() {
    const gaugeNumber = document.querySelector('.gauge-number');
    if (!gaugeNumber) return;
    
    setInterval(() => {
        // Small random fluctuation
        const baseValue = 78;
        const fluctuation = Math.floor(Math.random() * 5) - 2;
        const newValue = Math.max(0, Math.min(100, baseValue + fluctuation));
        
        gaugeNumber.textContent = newValue;
        
        // Update gauge fill
        const gaugeFill = document.querySelector('.gauge-fill');
        if (gaugeFill) {
            const maxOffset = 251.2;
            const newOffset = maxOffset * (1 - newValue / 100);
            gaugeFill.style.strokeDashoffset = newOffset;
        }
    }, 5000);
}

// Initialize simulation after page load
window.addEventListener('load', () => {
    setTimeout(simulateVitalityUpdates, 3000);
});

// Alert card interactions
document.querySelectorAll('.alert-card').forEach(card => {
    card.addEventListener('mouseenter', function() {
        this.style.transform = 'translateY(-8px)';
    });
    
    card.addEventListener('mouseleave', function() {
        this.style.transform = 'translateY(0)';
    });
});

// Feature card hover effects
document.querySelectorAll('.feature-card').forEach(card => {
    card.addEventListener('mouseenter', function() {
        const icon = this.querySelector('.feature-icon');
        if (icon) {
            icon.style.transform = 'scale(1.1) rotate(5deg)';
            icon.style.transition = 'transform 0.3s ease';
        }
    });
    
    card.addEventListener('mouseleave', function() {
        const icon = this.querySelector('.feature-icon');
        if (icon) {
            icon.style.transform = 'scale(1) rotate(0)';
        }
    });
});

// Table row hover effect
document.querySelectorAll('.table-row').forEach(row => {
    row.addEventListener('mouseenter', function() {
        this.style.background = 'rgba(139, 92, 246, 0.05)';
    });
    
    row.addEventListener('mouseleave', function() {
        this.style.background = '';
    });
});

// Protocol card pulse animation on hover
document.querySelectorAll('.protocol-card').forEach(card => {
    card.addEventListener('mouseenter', function() {
        const icon = this.querySelector('.protocol-icon');
        if (icon) {
            icon.style.animation = 'pulse-icon 0.6s ease';
        }
    });
    
    card.addEventListener('animationend', function() {
        const icon = this.querySelector('.protocol-icon');
        if (icon) {
            icon.style.animation = '';
        }
    });
});

// Add keyframe for icon pulse
const style = document.createElement('style');
style.textContent = `
    @keyframes pulse-icon {
        0%, 100% { transform: scale(1); }
        50% { transform: scale(1.2); }
    }
    
    .animate-in {
        opacity: 1 !important;
        transform: translateY(0) !important;
    }
    
    .nav-links.active {
        display: flex;
        flex-direction: column;
        position: absolute;
        top: 100%;
        left: 0;
        right: 0;
        background: rgba(10, 10, 15, 0.98);
        padding: 20px;
        border-bottom: 1px solid var(--border-color);
    }
`;
document.head.appendChild(style);

// Progress bar animation for factor bars
function animateFactorBars() {
    const factorFills = document.querySelectorAll('.factor-fill');
    
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const fill = entry.target;
                const width = fill.style.width;
                fill.style.width = '0';
                setTimeout(() => {
                    fill.style.transition = 'width 1s ease';
                    fill.style.width = width;
                }, 100);
                observer.unobserve(fill);
            }
        });
    }, { threshold: 0.5 });
    
    factorFills.forEach(fill => observer.observe(fill));
}

// Initialize factor bar animations
document.addEventListener('DOMContentLoaded', animateFactorBars);

// Coverage card expand/collapse
document.querySelectorAll('.coverage-card').forEach(card => {
    const header = card.querySelector('.coverage-header');
    const payout = card.querySelector('.coverage-payout');
    
    if (header && payout) {
        header.style.cursor = 'pointer';
        header.addEventListener('click', () => {
            payout.style.display = payout.style.display === 'none' ? 'flex' : 'none';
        });
    }
});

// DAO structure hover effect
document.querySelectorAll('.dao-role').forEach(role => {
    role.addEventListener('mouseenter', function() {
        this.style.background = 'rgba(139, 92, 246, 0.2)';
        this.style.borderColor = 'rgba(139, 92, 246, 0.5)';
    });
    
    role.addEventListener('mouseleave', function() {
        this.style.background = '';
        this.style.borderColor = '';
    });
});

// Install button click handlers
document.querySelectorAll('.install-actions .btn').forEach(btn => {
    btn.addEventListener('click', function(e) {
        if (this.getAttribute('href') === '#') {
            e.preventDefault();
            
            // Show coming soon notification
            const notification = document.createElement('div');
            notification.style.cssText = `
                position: fixed;
                bottom: 20px;
                right: 20px;
                background: var(--accent-primary);
                color: white;
                padding: 16px 24px;
                border-radius: var(--radius-md);
                font-weight: 600;
                z-index: 10000;
                animation: slideIn 0.3s ease;
            `;
            notification.textContent = 'Coming soon to Clawnch Hub!';
            document.body.appendChild(notification);
            
            setTimeout(() => {
                notification.style.animation = 'slideOut 0.3s ease';
                setTimeout(() => notification.remove(), 300);
            }, 3000);
        }
    });
});

// Add slide animations
const slideStyle = document.createElement('style');
slideStyle.textContent = `
    @keyframes slideIn {
        from { transform: translateX(100%); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
    
    @keyframes slideOut {
        from { transform: translateX(0); opacity: 1; }
        to { transform: translateX(100%); opacity: 0; }
    }
`;
document.head.appendChild(slideStyle);

console.log('🐾 ClawRenew - Agent Restoration Protocol loaded');
console.log('📊 Vitality monitoring active');
console.log('🛡️ ZOID-powered insurance ready');
