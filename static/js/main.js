// ========================================
// DARK/LIGHT MODE TOGGLE
// ========================================
const themeToggle = document.getElementById('themeToggle');
const htmlElement = document.documentElement;
const themeIcon = themeToggle.querySelector('i');

// Check for saved theme preference or default to dark
const savedTheme = localStorage.getItem('theme') || 'dark';
htmlElement.setAttribute('data-theme', savedTheme);
updateThemeIcon(savedTheme);

// Toggle theme on button click
themeToggle.addEventListener('click', () => {
    const currentTheme = htmlElement.getAttribute('data-theme');
    const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
    
    htmlElement.setAttribute('data-theme', newTheme);
    localStorage.setItem('theme', newTheme);
    updateThemeIcon(newTheme);
    
    // Update navbar color
    updateNavbarColor();
});

function updateThemeIcon(theme) {
    if (theme === 'dark') {
        themeIcon.classList.remove('fa-sun');
        themeIcon.classList.add('fa-moon');
    } else {
        themeIcon.classList.remove('fa-moon');
        themeIcon.classList.add('fa-sun');
    }
}

function updateNavbarColor() {
    const navbar = document.getElementById('navbar');
    const currentTheme = htmlElement.getAttribute('data-theme');
    
    if (currentTheme === 'light') {
        navbar.classList.remove('navbar-dark');
        navbar.classList.add('navbar-light');
    } else {
        navbar.classList.remove('navbar-light');
        navbar.classList.add('navbar-dark');
    }
}

// ========================================
// INITIALIZE AOS (ANIMATE ON SCROLL)
// ========================================
AOS.init({
    duration: 1000,
    once: true,
    offset: 100
});

// ========================================
// INITIALIZE TYPED.JS (TYPING EFFECT)
// ========================================
var typed = new Typed('.typing-text', {
    strings: ['Full-Stack Developer', 'Mobile App Expert', 'UI/UX Designer', 'Problem Solver'],
    typeSpeed: 50,
    backSpeed: 30,
    loop: true,
    backDelay: 2000
});

// ========================================
// INITIALIZE PARTICLES.JS (BACKGROUND ANIMATION)
// ========================================
if (document.getElementById('particles-js')) {
    particlesJS("particles-js", {
        "particles": {
            "number": {
                "value": 80,
                "density": {
                    "enable": true,
                    "value_area": 800
                }
            },
            "color": {
                "value": "#3b82f6"
            },
            "shape": {
                "type": "circle"
            },
            "opacity": {
                "value": 0.5,
                "random": false
            },
            "size": {
                "value": 3,
                "random": true
            },
            "line_linked": {
                "enable": true,
                "distance": 150,
                "color": "#3b82f6",
                "opacity": 0.4,
                "width": 1
            },
            "move": {
                "enable": true,
                "speed": 4,
                "direction": "none",
                "random": false,
                "straight": false,
                "out_mode": "out",
                "bounce": false
            }
        },
        "interactivity": {
            "detect_on": "canvas",
            "events": {
                "onhover": {
                    "enable": true,
                    "mode": "repulse"
                },
                "onclick": {
                    "enable": true,
                    "mode": "push"
                },
                "resize": true
            },
            "modes": {
                "repulse": {
                    "distance": 100,
                    "duration": 0.4
                }
            }
        },
        "retina_detect": true
    });
}

// ========================================
// PAYMENT MODAL FUNCTIONS
// ========================================
let currentServiceId = null;

function openPaymentModal(serviceName, servicePrice, serviceId) {
    document.getElementById('payServiceName').innerText = serviceName;
    document.getElementById('payServicePrice').innerText = servicePrice;
    currentServiceId = serviceId;
    
    var paymentModal = new bootstrap.Modal(document.getElementById('paymentModal'));
    paymentModal.show();
}

function processPayment() {
    const phone = document.getElementById('mpesaPhone').value;
    const clientName = document.getElementById('clientName').value;
    const clientEmail = document.getElementById('clientEmail').value;
    const responseDiv = document.getElementById('paymentResponse');
    
    // Validation
    if (!phone || !clientName || !clientEmail) {
        responseDiv.innerHTML = '<div class="alert alert-danger">Please fill in all fields</div>';
        return;
    }
    
    if (!phone.startsWith('254')) {
        responseDiv.innerHTML = '<div class="alert alert-danger">Phone number should start with 254</div>';
        return;
    }
    
    // Show loading
    responseDiv.innerHTML = '<div class="alert alert-info"><div class="spinner-border spinner-border-sm"></div> Processing payment...</div>';
    
    // Send to backend
    fetch('/api/mpesa/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCookie('csrftoken')
        },
        body: JSON.stringify({
            phone: phone,
            amount: 1000,
            service_id: currentServiceId,
            client_name: clientName,
            client_email: clientEmail
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.status === 'success') {
            responseDiv.innerHTML = '<div class="alert alert-success">' + data.message + '</div>';
            setTimeout(() => {
                bootstrap.Modal.getInstance(document.getElementById('paymentModal')).hide();
            }, 3000);
        } else {
            responseDiv.innerHTML = '<div class="alert alert-danger">Payment failed. Please try again.</div>';
        }
    })
    .catch(error => {
        console.error('Error:', error);
        responseDiv.innerHTML = '<div class="alert alert-danger">An error occurred. Please try again.</div>';
    });
}

// ========================================
// CONTACT FORM HANDLING
// ========================================
document.getElementById('contactForm').addEventListener('submit', function(e) {
    e.preventDefault();
    
    const form = this;
    const formData = new FormData(form);
    const responseDiv = document.getElementById('formResponse');
    
    // Show loading
    responseDiv.innerHTML = '<div class="alert alert-info"><div class="spinner-border spinner-border-sm"></div> Sending message...</div>';
    
    fetch('/contact/', {
        method: 'POST',
        body: formData,
        headers: {
            'X-CSRFToken': getCookie('csrftoken')
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.status === 'success') {
            responseDiv.innerHTML = '<div class="alert alert-success">' + data.message + '</div>';
            form.reset();
        } else {
            responseDiv.innerHTML = '<div class="alert alert-danger">Failed to send message. Please try again.</div>';
        }
    })
    .catch(error => {
        console.error('Error:', error);
        responseDiv.innerHTML = '<div class="alert alert-danger">An error occurred. Please try again.</div>';
    });
});

// ========================================
// HELPER FUNCTION TO GET CSRF TOKEN
// ========================================
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

// ========================================
// NAVBAR SCROLL EFFECT
// ========================================
window.addEventListener('scroll', function() {
    const navbar = document.getElementById('navbar');
    if (window.scrollY > 50) {
        navbar.style.background = 'rgba(0, 0, 0, 0.95)';
    } else {
        const currentTheme = htmlElement.getAttribute('data-theme');
        if (currentTheme === 'light') {
            navbar.style.background = 'rgba(255, 255, 255, 0.95)';
        } else {
            navbar.style.background = 'rgba(0, 0, 0, 0.8)';
        }
    }
});

// ========================================
// TRACK CV DOWNLOADS
// ========================================
document.querySelectorAll('a[href*="download-cv"]').forEach(link => {
    link.addEventListener('click', function() {
        fetch('/api/analytics/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded',
                'X-CSRFToken': getCookie('csrftoken')
            },
            body: 'metric=cv_downloads&value=1'
        });
    });
});

// ========================================
// SMOOTH SCROLL FOR ANCHOR LINKS
// ========================================
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function(e) {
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

// ========================================
// CONSOLE MESSAGE FOR DEVELOPERS
// ========================================
console.log('%c Developed by Excellent Munene Kyalo ', 'background: #0d6efd; color: white; padding: 10px; font-size: 16px;');
console.log('%c Full-Stack Developer & Mobile App Expert ', 'color: #0d6efd; font-size: 14px;');