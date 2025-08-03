// ===== Gestion du panier d'achat =====
class ShoppingCart {
    constructor() {
        this.items = [];
        this.loadFromStorage();
        this.bindEvents();
        this.updateDisplay();
    }
    
    // Charger le panier depuis le localStorage
    loadFromStorage() {
        const savedCart = localStorage.getItem('smartSalesCart');
        if (savedCart) {
            this.items = JSON.parse(savedCart);
        }
    }
    
    // Sauvegarder le panier dans le localStorage
    saveToStorage() {
        localStorage.setItem('smartSalesCart', JSON.stringify(this.items));
    }
    
    // Ajouter un produit au panier
    addItem(product) {
        const existingItem = this.items.find(item => 
            item.produit === product.produit && item.categorie === product.categorie
        );
        
        if (existingItem) {
            existingItem.quantite += product.quantite;
            existingItem.prix_total = existingItem.quantite * existingItem.prix_unitaire;
        } else {
            this.items.push({
                ...product,
                prix_total: product.quantite * product.prix_unitaire
            });
        }
        
        this.saveToStorage();
        this.updateDisplay();
        SmartSales.showToast(`${product.produit} ajouté au panier`, 'success');
    }
    
    // Retirer un produit du panier
    removeItem(index) {
        const item = this.items[index];
        this.items.splice(index, 1);
        this.saveToStorage();
        this.updateDisplay();
        SmartSales.showToast(`${item.produit} retiré du panier`, 'info');
    }
    
    // Mettre à jour la quantité
    updateQuantity(index, quantity) {
        if (quantity <= 0) {
            this.removeItem(index);
            return;
        }
        
        this.items[index].quantite = quantity;
        this.items[index].prix_total = quantity * this.items[index].prix_unitaire;
        this.saveToStorage();
        this.updateDisplay();
    }
    
    // Vider le panier
    clear() {
        this.items = [];
        this.saveToStorage();
        this.updateDisplay();
    }
    
    // Calculer le total
    getTotal() {
        return this.items.reduce((total, item) => total + item.prix_total, 0);
    }
    
    // Mettre à jour l'affichage
    updateDisplay() {
        const cartItemsContainer = document.getElementById('cart-items');
        const cartCount = document.getElementById('cart-count');
        const cartTotal = document.getElementById('cart-total');
        const validateButton = document.getElementById('validate-purchase');
        
        // Mettre à jour le compteur
        cartCount.textContent = this.items.length;
        
        // Mettre à jour le total
        cartTotal.textContent = SmartSales.formatCurrency(this.getTotal());
        
        // Activer/désactiver le bouton de validation
        validateButton.disabled = this.items.length === 0;
        
        // Afficher les items
        if (this.items.length === 0) {
            cartItemsContainer.innerHTML = `
                <p class="text-muted text-center py-4">
                    <i class="fas fa-shopping-basket fa-3x d-block mb-3"></i>
                    Votre panier est vide
                </p>
            `;
        } else {
            cartItemsContainer.innerHTML = this.items.map((item, index) => `
                <div class="cart-item">
                    <div class="d-flex justify-content-between align-items-start">
                        <div class="flex-grow-1">
                            <h6 class="mb-1">${item.produit}</h6>
                            <small class="text-muted">${item.categorie}</small>
                        </div>
                        <button class="btn btn-sm btn-outline-danger" onclick="cart.removeItem(${index})">
                            <i class="fas fa-times"></i>
                        </button>
                    </div>
                    <div class="d-flex justify-content-between align-items-center mt-2">
                        <div class="input-group input-group-sm" style="width: 120px;">
                            <button class="btn btn-outline-secondary" onclick="cart.updateQuantity(${index}, ${item.quantite - 1})">
                                <i class="fas fa-minus"></i>
                            </button>
                            <input type="number" class="form-control text-center" value="${item.quantite}" 
                                   onchange="cart.updateQuantity(${index}, parseInt(this.value))" min="1">
                            <button class="btn btn-outline-secondary" onclick="cart.updateQuantity(${index}, ${item.quantite + 1})">
                                <i class="fas fa-plus"></i>
                            </button>
                        </div>
                        <span class="fw-bold">${SmartSales.formatCurrency(item.prix_total)}</span>
                    </div>
                </div>
            `).join('');
        }
    }
    
    // Lier les événements
    bindEvents() {
        // Boutons d'ajout au panier
        document.addEventListener('click', (e) => {
            if (e.target.closest('.add-to-cart')) {
                e.preventDefault();
                const button = e.target.closest('.add-to-cart');
                const productCard = button.closest('.product-item');
                const quantityInput = productCard.querySelector('.quantity-input');
                
                const product = {
                    produit: button.dataset.product,
                    categorie: button.dataset.category,
                    prix_unitaire: parseFloat(button.dataset.price),
                    quantite: parseInt(quantityInput.value)
                };
                
                // Vérifier le stock
                this.checkStock(product.produit, product.quantite)
                    .then(stockInfo => {
                        if (stockInfo.available) {
                            this.addItem(product);
                            quantityInput.value = 1; // Réinitialiser
                        } else {
                            SmartSales.showToast(
                                `Stock insuffisant. Seulement ${stockInfo.stock} unités disponibles`,
                                'danger'
                            );
                        }
                    });
            }
        });
        
        // Validation du panier
        const validateButton = document.getElementById('validate-purchase');
        if (validateButton) {
            validateButton.addEventListener('click', () => this.showConfirmModal());
        }
        
        // Confirmation d'achat
        const confirmButton = document.getElementById('confirm-purchase');
        if (confirmButton) {
            confirmButton.addEventListener('click', () => this.validatePurchase());
        }
    }
    
    // Vérifier le stock
    async checkStock(productName, quantity) {
        try {
            const response = await SmartSales.fetchAPI(`/buyer/api/check-stock/${encodeURIComponent(productName)}`);
            return {
                available: response.stock >= quantity,
                stock: response.stock,
                status: response.status
            };
        } catch (error) {
            console.error('Erreur vérification stock:', error);
            return { available: true, stock: 999 }; // Par défaut si erreur
        }
    }
    
    // Afficher le modal de confirmation
    showConfirmModal() {
        const modal = new bootstrap.Modal(document.getElementById('confirmModal'));
        const summaryContainer = document.getElementById('purchase-summary');
        
        // Générer le résumé
        summaryContainer.innerHTML = `
            <table class="table table-sm">
                <thead>
                    <tr>
                        <th>Produit</th>
                        <th>Qté</th>
                        <th>Prix</th>
                    </tr>
                </thead>
                <tbody>
                    ${this.items.map(item => `
                        <tr>
                            <td>${item.produit}</td>
                            <td>${item.quantite}</td>
                            <td>${SmartSales.formatCurrency(item.prix_total)}</td>
                        </tr>
                    `).join('')}
                </tbody>
                <tfoot>
                    <tr class="fw-bold">
                        <td colspan="2">Total</td>
                        <td>${SmartSales.formatCurrency(this.getTotal())}</td>
                    </tr>
                </tfoot>
            </table>
        `;
        
        modal.show();
    }
    
    // Valider l'achat
    async validatePurchase() {
        SmartSales.showLoader();
        
        try {
            const response = await fetch('/buyer/api/validate-purchase', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ items: this.items }),
                credentials: 'same-origin'  // Important pour les cookies de session
            });
            
            // Vérifier si on a été redirigé (problème d'auth)
            if (response.redirected || response.status === 302) {
                SmartSales.showToast('Session expirée. Veuillez vous reconnecter.', 'warning');
                setTimeout(() => window.location.reload(), 2000);
                return;
            }
            
            const data = await response.json();
            
            if (!response.ok) {
                throw new Error(data.message || 'Erreur lors de la validation');
            }
            
            if (data.success) {
                // Fermer le modal
                const modal = bootstrap.Modal.getInstance(document.getElementById('confirmModal'));
                if (modal) modal.hide();
                
                // Vider le panier
                this.clear();
                
                // Afficher le succès avec option de téléchargement
                let successMessage = `Achat validé avec succès ! N° Facture: ${data.invoice_number}`;
                
                if (data.pdf_generated && data.pdf_download_url) {
                    // Proposer le téléchargement de la facture
                    const downloadChoice = confirm(
                        `${successMessage}\n\nVoulez-vous télécharger votre facture PDF maintenant ?`
                    );
                    
                    if (downloadChoice) {
                        // Télécharger la facture
                        window.open(data.pdf_download_url, '_blank');
                    }
                }
                
                SmartSales.showToast(successMessage, 'success');
                
                // Rediriger vers l'historique après 3 secondes
                setTimeout(() => {
                    window.location.href = '/buyer/history';
                }, 3000);
            } else {
                SmartSales.showToast(data.message || 'Erreur lors de la validation', 'danger');
            }
        } catch (error) {
            console.error('Erreur validation:', error);
            SmartSales.showToast(error.message || 'Erreur lors de la validation de l\'achat', 'danger');
        } finally {
            SmartSales.hideLoader();
        }
    }
}

// ===== Filtrage et recherche des produits =====
function initProductFilters() {
    const categorySelect = document.getElementById('category-select');
    const searchInput = document.getElementById('search-input');
    
    // Filtrage par catégorie
    categorySelect.addEventListener('change', filterProducts);
    
    // Recherche
    searchInput.addEventListener('input', filterProducts);
    
    function filterProducts() {
        const selectedCategory = categorySelect.value.toLowerCase();
        const searchTerm = searchInput.value.toLowerCase();
        
        document.querySelectorAll('.category-section').forEach(section => {
            const category = section.dataset.category.toLowerCase();
            const shouldShowCategory = !selectedCategory || category === selectedCategory;
            
            if (shouldShowCategory && !searchTerm) {
                section.style.display = 'block';
                section.querySelectorAll('.product-item').forEach(item => {
                    item.style.display = 'block';
                });
            } else if (shouldShowCategory && searchTerm) {
                let hasVisibleProducts = false;
                
                section.querySelectorAll('.product-item').forEach(item => {
                    const productName = item.dataset.product.toLowerCase();
                    if (productName.includes(searchTerm)) {
                        item.style.display = 'block';
                        hasVisibleProducts = true;
                    } else {
                        item.style.display = 'none';
                    }
                });
                
                section.style.display = hasVisibleProducts ? 'block' : 'none';
            } else {
                section.style.display = 'none';
            }
        });
    }
}

// ===== Animation des cartes produits =====
function initProductAnimations() {
    const productCards = document.querySelectorAll('.product-card');
    
    productCards.forEach(card => {
        card.addEventListener('mouseenter', function() {
            this.style.transform = 'translateY(-5px) scale(1.02)';
        });
        
        card.addEventListener('mouseleave', function() {
            this.style.transform = 'translateY(0) scale(1)';
        });
    });
}

// ===== Initialisation =====
let cart;

document.addEventListener('DOMContentLoaded', function() {
    // Initialiser le panier
    cart = new ShoppingCart();
    window.cart = cart; // Pour l'accès global
    
    // Initialiser les filtres
    initProductFilters();
    
    // Initialiser les animations
    initProductAnimations();
    
    // Raccourcis clavier
    document.addEventListener('keydown', (e) => {
        // Ctrl+K pour focus sur la recherche
        if (e.ctrlKey && e.key === 'k') {
            e.preventDefault();
            document.getElementById('search-input').focus();
        }
    });
});