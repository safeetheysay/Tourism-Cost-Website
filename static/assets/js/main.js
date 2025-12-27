// Professional Admin Login JavaScript
document.addEventListener('DOMContentLoaded', function() {
    // DOM Elements
    const loginForm = document.getElementById('adminLoginForm');
    const passwordInput = document.getElementById('password');
    const togglePassword = document.getElementById('togglePassword');
    const toast = document.getElementById('loginToast');
    const toastMessage = toast.querySelector('.toast-message');
    const toastClose = toast.querySelector('.toast-close');
    const lastAttemptSpan = document.getElementById('lastAttempt');
    
    // Initialize
    updateLastAttempt();
    
    // Password visibility toggle
    if (togglePassword && passwordInput) {
        togglePassword.addEventListener('click', function() {
            const type = passwordInput.getAttribute('type') === 'password' ? 'text' : 'password';
            passwordInput.setAttribute('type', type);
            
            const eyeIcon = this.querySelector('i');
            eyeIcon.classList.toggle('fa-eye');
            eyeIcon.classList.toggle('fa-eye-slash');
            
            // Add subtle animation
            this.style.transform = 'scale(0.9)';
            setTimeout(() => {
                this.style.transform = 'scale(1)';
            }, 150);
        });
    }
    
    // Form submission
    if (loginForm) {
        loginForm.addEventListener('submit', function(e) {
            e.preventDefault();
            
            const username = document.getElementById('username').value.trim();
            const password = document.getElementById('password').value.trim();
            const rememberMe = document.getElementById('rememberMe').checked;
            
            // Update last attempt
            updateLastAttempt();
            
            // Validation
            if (!username || !password) {
                showToast('Please fill in all required fields', 'error');
                shakeElement(loginForm);
                return;
            }
            
            // Show loading state
            const submitBtn = this.querySelector('.btn-login');
            const originalText = submitBtn.innerHTML;
            submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i><span>Authenticating...</span>';
            submitBtn.disabled = true;
            
            // Simulate API call with delay (replace with actual fetch)
            setTimeout(() => {
                // Demo credentials (replace with actual authentication)
                const validCredentials = [
                    { user: 'administrator', pass: 'Admin@2024!' },
                    { user: 'admin', pass: 'admin123' },
                    { user: 'superadmin', pass: 'Super@2024!' }
                ];
                
                const isValid = validCredentials.some(cred => 
                    username === cred.user && password === cred.pass
                );
                
                if (isValid) {
                    showToast('✓ Authentication successful! Redirecting...', 'success');
                    
                    // Store session if "Remember me" is checked
                    if (rememberMe) {
                        localStorage.setItem('admin_session', 'active');
                    }
                    
                    // Redirect after delay
                    setTimeout(() => {
                        window.location.href = '/admin/dashboard'; // Change to your actual route
                    }, 1500);
                    
                } else {
                    showToast('✗ Invalid credentials. Access denied.', 'error');
                    shakeElement(loginForm);
                    
                    // Reset form
                    submitBtn.innerHTML = originalText;
                    submitBtn.disabled = false;
                    passwordInput.value = '';
                    
                    // Log failed attempt (in real app, send to server)
                    console.warn(`Failed login attempt: ${username}`);
                }
            }, 1200); // Simulated network delay
        });
    }
    
    // Toast functions
    toastClose.addEventListener('click', function() {
        hideToast();
    });
    
    // Auto-hide toast after 5 seconds
    function autoHideToast() {
        setTimeout(() => {
            hideToast();
        }, 5000);
    }
    
    function showToast(message, type = 'info') {
        toastMessage.textContent = message;
        toast.style.display = 'block';
        
        // Set icon based on type
        const icon = toast.querySelector('i');
        if (type === 'success') {
            icon.className = 'fas fa-check-circle';
            icon.style.color = '#22c55e';
        } else if (type === 'error') {
            icon.className = 'fas fa-exclamation-circle';
            icon.style.color = '#ef4444';
        } else {
            icon.className = 'fas fa-info-circle';
            icon.style.color = '#3b82f6';
        }
        
        autoHideToast();
    }
    
    function hideToast() {
        toast.style.display = 'none';
    }
    
    // Utility functions
    function updateLastAttempt() {
        if (lastAttemptSpan) {
            const now = new Date();
            const timeString = now.toLocaleTimeString([], { 
                hour: '2-digit', 
                minute: '2-digit',
                second: '2-digit'
            });
            const dateString = now.toLocaleDateString();
            lastAttemptSpan.textContent = `${dateString} ${timeString}`;
        }
    }
    
    function shakeElement(element) {
        element.style.animation = 'none';
        setTimeout(() => {
            element.style.animation = 'shake 0.5s cubic-bezier(.36,.07,.19,.97) both';
        }, 10);
    }
    
    // Add shake animation to page
    const style = document.createElement('style');
    style.textContent = `
        @keyframes shake {
            10%, 90% { transform: translate3d(-1px, 0, 0); }
            20%, 80% { transform: translate3d(2px, 0, 0); }
            30%, 50%, 70% { transform: translate3d(-4px, 0, 0); }
            40%, 60% { transform: translate3d(4px, 0, 0); }
        }
    `;
    document.head.appendChild(style);
    
    // Forgot password link
    const forgotLink = document.querySelector('.forgot-link');
    if (forgotLink) {
        forgotLink.addEventListener('click', function(e) {
            e.preventDefault();
            showToast('Please contact system administrator: admin@travelpackages.com', 'info');
        });
    }
    
    // Demo credentials auto-fill (for testing)
    const demoCredentials = document.querySelector('.demo-credentials');
    if (demoCredentials) {
        demoCredentials.addEventListener('click', function(e) {
            if (e.target.classList.contains('demo-value')) {
                const text = e.target.textContent;
                navigator.clipboard.writeText(text).then(() => {
                    showToast(`Copied: ${text}`, 'success');
                });
            }
        });
    }
    
    // Input focus effects
    const inputs = document.querySelectorAll('input');
    inputs.forEach(input => {
        input.addEventListener('focus', function() {
            this.parentElement.classList.add('focused');
        });
        
        input.addEventListener('blur', function() {
            this.parentElement.classList.remove('focused');
        });
    });
});