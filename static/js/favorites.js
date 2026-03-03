/**
 * favorites.js - Gestion complète des favoris avec AJAX
 * Version améliorée avec notifications et compteur dynamique
 */

// ============================================
// ✅ VARIABLES GLOBALES
// ============================================
let favoritesCache = {
    count: 0,
    lastUpdate: 0
};

// ============================================
// ✅ FONCTIONS UTILITAIRES
// ============================================

/**
 * Vérifie si l'utilisateur est connecté
 */
function isUserAuthenticated() {
    return document.body.dataset.userAuthenticated === 'true' ||
           document.querySelector('.user-menu-desktop') !== null;
}

/**
 * Récupère le token CSRF
 */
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

// ============================================
// ✅ GESTION DES FAVORIS
// ============================================

/**
 * Ajoute ou retire un produit des favoris
 */
function toggleFavorite(slug, event) {
    // Empêcher les appels multiples
    if (event) {
        event.preventDefault();
        event.stopPropagation();
    }

    const button = event ? event.currentTarget : null;

    // Vérifier l'authentification
    if (!isUserAuthenticated()) {
        showNotification('🔐 Connectez-vous pour ajouter aux favoris', 'info');
        setTimeout(() => {
            window.location.href = '/loginUser/';
        }, 1500);
        return;
    }

    // Désactiver temporairement le bouton
    if (button) {
        button.disabled = true;
        button.style.opacity = '0.7';
        button.style.cursor = 'wait';
    }

    const csrfToken = getCookie('csrftoken');

    fetch(`/product/${slug}/toggle-favorite/`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': csrfToken,
        },
        body: JSON.stringify({})
    })
    .then(response => {
        if (!response.ok) throw new Error('Erreur réseau');
        return response.json();
    })
    .then(data => {
        if (data.success) {
            // Mettre à jour le bouton
            updateFavoriteButton(button, data.is_favorite);

            // Afficher la notification
            showNotification(
                data.is_favorite ? '❤️ Ajouté aux favoris' : '🤍 Retiré des favoris',
                data.is_favorite ? 'success' : 'info'
            );

            // Mettre à jour le compteur
            updateFavoritesCount(data.favorites_count);

            // Enregistrer la mise à jour pour la notification
            localStorage.setItem('lastFavoriteUpdate', Date.now());
        } else {
            throw new Error(data.error || 'Erreur inconnue');
        }
    })
    .catch(error => {
        console.error('Erreur:', error);
        showNotification('❌ Erreur lors de la mise à jour', 'error');
    })
    .finally(() => {
        // Réactiver le bouton
        if (button) {
            setTimeout(() => {
                button.disabled = false;
                button.style.opacity = '1';
                button.style.cursor = 'pointer';
            }, 500);
        }
    });
}

/**
 * Met à jour l'apparence d'un bouton favori
 */
function updateFavoriteButton(button, isFavorite) {
    if (!button) return;

    if (isFavorite) {
        button.classList.add('favorite-active');
        button.innerHTML = '❤️ Favori';
        button.setAttribute('aria-label', 'Retirer des favoris');
        button.style.backgroundColor = '#ff6b6b';
        button.style.color = 'white';
        button.style.borderColor = '#ff6b6b';
    } else {
        button.classList.remove('favorite-active');
        button.innerHTML = '🤍 Favoris';
        button.setAttribute('aria-label', 'Ajouter aux favoris');
        button.style.backgroundColor = '#f0f0f0';
        button.style.color = '#333';
        button.style.borderColor = '#ddd';
    }
}

/**
 * Vérifie l'état d'un favori
 */
function checkFavoriteStatus(slug, button) {
    if (!isUserAuthenticated()) return;

    fetch(`/product/${slug}/is-favorite/`, {
        method: 'GET',
        headers: { 'X-Requested-With': 'XMLHttpRequest' }
    })
    .then(response => response.json())
    .then(data => {
        if (button) updateFavoriteButton(button, data.is_favorite);
        updateFavoritesCount(data.favorites_count);
    })
    .catch(error => console.error('Erreur lors de la vérification:', error));
}

// ============================================
// ✅ GESTION DU COMPTEUR
// ============================================

/**
 * Met à jour le compteur de favoris
 */
function updateFavoritesCount(count) {
    // Mettre en cache
    favoritesCache.count = count;
    favoritesCache.lastUpdate = Date.now();

    // Mettre à jour dans la navbar desktop
    const countElement = document.getElementById('favorites-count');
    if (countElement) {
        const oldCount = parseInt(countElement.textContent) || 0;
        countElement.textContent = count;
        countElement.style.display = count > 0 ? 'flex' : 'none';

        // Animation si le nombre change
        if (count !== oldCount) {
            countElement.style.animation = 'none';
            setTimeout(() => {
                countElement.style.animation = 'pulse 0.3s ease';
            }, 10);
        }
    }

    // Mettre à jour dans le menu mobile
    const mobileCountElement = document.getElementById('favorites-count-mobile');
    if (mobileCountElement) {
        mobileCountElement.textContent = count > 0 ? `(${count})` : '';
    }

    // Mettre à jour le titre du tooltip
    const tooltipText = document.getElementById('favorites-tooltip-text');
    if (tooltipText) {
        tooltipText.textContent = count > 0
            ? `${count} produit${count > 1 ? 's' : ''} en favoris`
            : 'Mes favoris';
    }
}

/**
 * Récupère le compteur depuis l'API
 */
function fetchFavoritesCount() {
    if (!isUserAuthenticated()) {
        updateFavoritesCount(0);
        return;
    }

    fetch('/api/favorites-count/', {
        method: 'GET',
        headers: { 'X-Requested-With': 'XMLHttpRequest' }
    })
    .then(response => response.json())
    .then(data => {
        updateFavoritesCount(data.count);
    })
    .catch(error => {
        console.error('Erreur lors de la récupération du compteur:', error);
    });
}

// ============================================
// ✅ NOTIFICATIONS ET VISIBILITÉ
// ============================================

/**
 * Vérifie si il y a de nouveaux favoris
 */
function checkNewFavorites() {
    const notification = document.getElementById('favorites-notification');
    if (!notification) return;

    const lastVisit = localStorage.getItem('lastFavoritesVisit') || 0;
    const lastUpdate = localStorage.getItem('lastFavoriteUpdate') || favoritesCache.lastUpdate;

    if (parseInt(lastUpdate) > parseInt(lastVisit)) {
        notification.style.opacity = '1';
    } else {
        notification.style.opacity = '0';
    }
}

/**
 * Enregistre la visite aux favoris
 */
function registerFavoritesVisit() {
    localStorage.setItem('lastFavoritesVisit', Date.now());

    const notification = document.getElementById('favorites-notification');
    if (notification) {
        notification.style.opacity = '0';
    }
}

/**
 * Affiche une notification
 */
function showNotification(message, type = 'info') {
    // Créer le container si nécessaire
    let notificationContainer = document.getElementById('notification-container');
    if (!notificationContainer) {
        notificationContainer = document.createElement('div');
        notificationContainer.id = 'notification-container';
        document.body.appendChild(notificationContainer);
    }

    // Créer la notification
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.textContent = message;
    notificationContainer.appendChild(notification);

    // Animation d'entrée
    setTimeout(() => {
        notification.classList.add('show');
    }, 10);

    // Suppression automatique après 3 secondes
    setTimeout(() => {
        notification.classList.remove('show');
        setTimeout(() => notification.remove(), 300);
    }, 3000);
}

// ============================================
// ✅ INITIALISATION
// ============================================

/**
 * Initialise tous les boutons favoris
 */
function initializeFavoriteButtons() {
    const favoriteButtons = document.querySelectorAll('[data-favorite-slug]');

    favoriteButtons.forEach(button => {
        const slug = button.getAttribute('data-favorite-slug');

        // Vérifier l'état initial
        checkFavoriteStatus(slug, button);

        // Ajouter l'écouteur d'événement
        button.addEventListener('click', function(e) {
            e.preventDefault();
            e.stopPropagation();
            toggleFavorite(slug, e);
        });
    });
}

/**
 * Initialise le lien favoris dans la navbar
 */
function initializeFavoritesLink() {
    const favoritesLink = document.getElementById('favorites-link');
    if (favoritesLink) {
        // Enregistrer la visite quand on clique
        favoritesLink.addEventListener('click', function() {
            registerFavoritesVisit();
        });

        // Ajouter le tooltip
        const tooltip = document.createElement('div');
        tooltip.className = 'favorites-tooltip';
        tooltip.id = 'favorites-tooltip';
        tooltip.innerHTML = `
            <span id="favorites-tooltip-text">Mes favoris</span>
            <div class="tooltip-arrow"></div>
        `;

        const container = favoritesLink.closest('.favorites-container') || favoritesLink.parentNode;
        if (container) {
            container.appendChild(tooltip);
        }
    }
}

/**
 * Initialisation principale
 */
document.addEventListener('DOMContentLoaded', function() {
    console.log('✅ favorites.js initialisé');

    // Initialiser les boutons favoris
    initializeFavoriteButtons();

    // Initialiser le lien favoris
    initializeFavoritesLink();

    // Vérifier si l'utilisateur est connecté
    if (isUserAuthenticated()) {
        // Récupérer le compteur initial
        fetchFavoritesCount();

        // Vérifier les nouveaux favoris
        checkNewFavorites();

        // Rafraîchir le compteur toutes les 30 secondes
        setInterval(fetchFavoritesCount, 30000);
    } else {
        updateFavoritesCount(0);
    }

    // Surveiller les changements d'état de connexion (si nécessaire)
    if (typeof window.onAuthStateChange !== 'undefined') {
        window.onAuthStateChange.push(function(isAuthenticated) {
            if (isAuthenticated) {
                fetchFavoritesCount();
                checkNewFavorites();
            } else {
                updateFavoritesCount(0);
            }
        });
    }
});

// ============================================
// ✅ API POUR LES AUTRES SCRIPTS
// ============================================
window.FavoritesManager = {
    toggle: toggleFavorite,
    getCount: () => favoritesCache.count,
    refresh: fetchFavoritesCount,
    showNotification: showNotification
};

// Exporter pour les tests
if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
        toggleFavorite,
        updateFavoritesCount,
        showNotification
    };
}