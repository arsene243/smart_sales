// JS principal
// ===== Configuration globale =====
const API_BASE_URL = '/';
const TOAST_DURATION = 3000;

// ===== Fonctions utilitaires =====
function showToast(message, type = 'info') {
    const toastHtml = `
        <div class="toast align-items-center text-white bg-${type} border-0" role="alert" aria-live="assertive" aria-atomic="true">
            <div class="d-flex">
                <div class="toast-body">
                    ${message}
                </div>
                <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast" aria-label="Close"></button>
            </div>
        </div>
    `;
    
    const toastContainer = document.getElementById('toast-container') || createToastContainer();
    toastContainer.insertAdjacentHTML('beforeend', toastHtml);
    
    const toastElement = toastContainer.lastElementChild;
    const toast = new bootstrap.Toast(toastElement, {
        delay: TOAST_DURATION
    });
    toast.show();
    
    toastElement.addEventListener('hidden.bs.toast', () => {
        toastElement.remove();
    });
}

function createToastContainer() {
    const container = document.createElement('div');
    container.id = 'toast-container';
    container.className = 'toast-container position-fixed bottom-0 end-0 p-3';
    document.body.appendChild(container);
    return container;
}

// ===== Fonction pour basculer la visibilité du mot de passe =====
function togglePassword(inputId) {
    const input = document.getElementById(inputId);
    const icon = document.getElementById(inputId + '-icon');
    
    if (input.type === 'password') {
        input.type = 'text';
        icon.classList.remove('fa-eye');
        icon.classList.add('fa-eye-slash');
    } else {
        input.type = 'password';
        icon.classList.remove('fa-eye-slash');
        icon.classList.add('fa-eye');
    }
}

// ===== Formater les nombres =====
function formatCurrency(amount) {
    return `${new Intl.NumberFormat('fr-FR').format(amount)} FCFA`;
}

function formatNumber(number) {
    return new Intl.NumberFormat('fr-FR').format(number);
}

// ===== Gestion des requêtes AJAX =====
async function fetchAPI(url, options = {}) {
    try {
        const response = await fetch(url, {
            ...options,
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            }
        });
        
        if (!response.ok) {
            throw new Error(`Erreur HTTP : ${response.status}`);
        }
        
        return await response.json();
    } catch (error) {
        console.error('Erreur API:', error);
        showToast('Une erreur est survenue', 'danger');
        throw error;
    }
}

// ===== Gestion du loader =====
function showLoader() {
    const loader = document.getElementById('main-loader') || createLoader();
    loader.classList.remove('d-none');
}

function hideLoader() {
    const loader = document.getElementById('main-loader');
    if (loader) {
        loader.classList.add('d-none');
    }
}

function createLoader() {
    const loader = document.createElement('div');
    loader.id = 'main-loader';
    loader.className = 'position-fixed top-0 start-0 w-100 h-100 d-flex align-items-center justify-content-center';
    loader.style.backgroundColor = 'rgba(0,0,0,0.5)';
    loader.style.zIndex = '9999';
    loader.innerHTML = `
        <div class="spinner-border text-light" role="status">
            <span class="visually-hidden">Chargement...</span>
        </div>
    `;
    document.body.appendChild(loader);
    return loader;
}

// ===== Confirmation avant action =====
function confirmAction(message, callback) {
    if (confirm(message)) {
        callback();
    }
}

// ===== Gestion des notifications =====
function updateNotificationCount() {
    const badge = document.getElementById('notif-count');
    if (badge) {
        fetchAPI('/api/notifications/count')
            .then(data => {
                badge.textContent = data.count;
                if (data.count === 0) {
                    badge.classList.add('d-none');
                } else {
                    badge.classList.remove('d-none');
                }
            })
            .catch(console.error);
    }
}

// ===== Validation de formulaire côté client =====
function validateForm(formId) {
    const form = document.getElementById(formId);
    if (!form) return false;
    
    const inputs = form.querySelectorAll('input[required], select[required], textarea[required]');
    let isValid = true;
    
    inputs.forEach(input => {
        if (!input.value.trim()) {
            input.classList.add('is-invalid');
            isValid = false;
        } else {
            input.classList.remove('is-invalid');
        }
    });
    
    return isValid;
}

// ===== Gestion des tableaux dynamiques =====
function initDataTable(tableId) {
    const table = document.getElementById(tableId);
    if (!table) return;
    
    // Ajouter la recherche
    const searchInput = document.createElement('input');
    searchInput.type = 'text';
    searchInput.className = 'form-control mb-3';
    searchInput.placeholder = 'Rechercher...';
    
    table.parentNode.insertBefore(searchInput, table);
    
    searchInput.addEventListener('input', (e) => {
        const searchTerm = e.target.value.toLowerCase();
        const rows = table.querySelectorAll('tbody tr');
        
        rows.forEach(row => {
            const text = row.textContent.toLowerCase();
            row.style.display = text.includes(searchTerm) ? '' : 'none';
        });
    });
}

// ===== Gestion des tooltips =====
function initTooltips() {
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
}

// ===== Gestion de la session =====
let sessionWarningShown = false;

function checkSession() {
    // Vérifier toutes les 5 minutes
    setInterval(() => {
        fetchAPI('/api/check-session')
            .then(data => {
                if (data.remainingTime < 300 && !sessionWarningShown) { // 5 minutes
                    sessionWarningShown = true;
                    showToast('Votre session expire dans 5 minutes', 'warning');
                }
            })
            .catch(() => {
                // Session expirée
                window.location.href = '/auth/login';
            });
    }, 300000); // 5 minutes
}

// ===== Animation au scroll =====
function initScrollAnimations() {
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -100px 0px'
    };
    
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('animate-visible');
                observer.unobserve(entry.target);
            }
        });
    }, observerOptions);
    
    document.querySelectorAll('.animate-on-scroll').forEach(el => {
        observer.observe(el);
    });
}

// ===== Gestion du thème sombre =====
function initThemeToggle() {
    const themeToggle = document.getElementById('theme-toggle');
    if (!themeToggle) return;
    
    const currentTheme = localStorage.getItem('theme') || 'light';
    document.documentElement.setAttribute('data-theme', currentTheme);
    
    themeToggle.addEventListener('click', () => {
        const newTheme = document.documentElement.getAttribute('data-theme') === 'light' ? 'dark' : 'light';
        document.documentElement.setAttribute('data-theme', newTheme);
        localStorage.setItem('theme', newTheme);
        
        // Changer l'icône
        const icon = themeToggle.querySelector('i');
        icon.classList.toggle('fa-moon');
        icon.classList.toggle('fa-sun');
    });
}

// ===== Export de données =====
function exportTableToCSV(tableId, filename = 'export.csv') {
    const table = document.getElementById(tableId);
    if (!table) return;
    
    let csv = [];
    const rows = table.querySelectorAll('tr');
    
    rows.forEach(row => {
        const cols = row.querySelectorAll('td, th');
        const rowData = Array.from(cols).map(col => col.textContent.trim());
        csv.push(rowData.join(','));
    });
    
    const csvString = csv.join('\n');
    const blob = new Blob([csvString], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);
    
    const link = document.createElement('a');
    link.href = url;
    link.download = filename;
    link.click();
    
    URL.revokeObjectURL(url);
}

// ===== Initialisation au chargement de la page =====
document.addEventListener('DOMContentLoaded', function() {
    // Initialiser les tooltips Bootstrap
    initTooltips();
    
    // Initialiser les animations au scroll
    initScrollAnimations();
    
    // Vérifier la session si l'utilisateur est connecté
    if (document.querySelector('.navbar .dropdown')) {
        checkSession();
    }
    
    // Mettre à jour le compteur de notifications
    updateNotificationCount();
    
    // Initialiser le toggle de thème
    initThemeToggle();
    
    // Auto-hide des alertes après 5 secondes
    const alerts = document.querySelectorAll('.alert:not(.alert-permanent)');
    alerts.forEach(alert => {
        setTimeout(() => {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 5000);
    });
    
    // Smooth scroll pour les ancres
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
    
    // Gestion du retour en haut
    const backToTop = document.getElementById('back-to-top');
    if (backToTop) {
        window.addEventListener('scroll', () => {
            if (window.scrollY > 300) {
                backToTop.style.display = 'block';
            } else {
                backToTop.style.display = 'none';
            }
        });
        
        backToTop.addEventListener('click', () => {
            window.scrollTo({
                top: 0,
                behavior: 'smooth'
            });
        });
    }
});

// ===== Export des fonctions pour utilisation externe =====
window.SmartSales = {
    showToast,
    showLoader,
    hideLoader,
    fetchAPI,
    formatCurrency,
    formatNumber,
    confirmAction,
    validateForm,
    exportTableToCSV
};