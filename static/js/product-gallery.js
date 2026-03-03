// Product Gallery JavaScript
class ProductGallery {
    constructor() {
        this.gallery = document.getElementById('gallery');
        this.mainImage = document.getElementById('mainImage');
        this.prevBtn = document.querySelector('.gallery-nav-btn.prev');
        this.nextBtn = document.querySelector('.gallery-nav-btn.next');
        this.thumbnails = document.querySelectorAll('.thumbnail-item');
        this.currentIndex = 0;

        this.init();
    }

    init() {
        this.setupEventListeners();
        this.updateNavigationButtons();
        this.setupKeyboardNavigation();
        this.setupThumbnailScroll();
    }

    setupEventListeners() {
        // Thumbnail click events
        this.thumbnails.forEach((thumbnail, index) => {
            thumbnail.addEventListener('click', () => {
                this.changeImage(index);
            });

            // Hover effects
            thumbnail.addEventListener('mouseenter', () => {
                this.addHoverEffects(thumbnail);
            });

            thumbnail.addEventListener('mouseleave', () => {
                this.removeHoverEffects(thumbnail);
            });
        });

        // Navigation buttons
        if (this.prevBtn) {
            this.prevBtn.addEventListener('click', () => this.slideGallery(-1));
        }

        if (this.nextBtn) {
            this.nextBtn.addEventListener('click', () => this.slideGallery(1));
        }

        // Auto-hide navigation buttons if few images
        if (this.thumbnails.length <= 4) {
            this.hideNavigationButtons();
        }
    }

    changeImage(index) {
        if (index >= 0 && index < this.thumbnails.length) {
            this.currentIndex = index;
            const thumbnail = this.thumbnails[index];
            const imageUrl = thumbnail.querySelector('img').src;

            // Update main image with fade effect
            this.fadeImage(imageUrl);

            // Update active thumbnail
            this.updateActiveThumbnail(index);

            // Scroll thumbnail into view if needed
            this.scrollThumbnailIntoView(thumbnail);

            // Update URL hash for deep linking (optional)
            this.updateUrlHash(index);
        }
    }

    fadeImage(imageUrl) {
        // Create fade effect
        this.mainImage.style.opacity = '0';

        setTimeout(() => {
            this.mainImage.src = imageUrl;
            this.mainImage.style.opacity = '1';

            // Add loading state handling
            this.mainImage.onload = () => {
                console.log('Image loaded successfully');
            };

            this.mainImage.onerror = () => {
                console.error('Failed to load image:', imageUrl);
                // Fallback to placeholder or first image
                if (this.thumbnails.length > 0) {
                    const fallbackUrl = this.thumbnails[0].querySelector('img').src;
                    this.mainImage.src = fallbackUrl;
                }
            };
        }, 20);
    }

    updateActiveThumbnail(index) {
        this.thumbnails.forEach((thumb, i) => {
            if (i === index) {
                thumb.classList.add('active');
                thumb.style.borderColor = '#667eea';
            } else {
                thumb.classList.remove('active');
                thumb.style.borderColor = 'transparent';
            }
        });
    }

    scrollThumbnailIntoView(thumbnail) {
        if (this.gallery && thumbnail) {
            const galleryRect = this.gallery.getBoundingClientRect();
            const thumbRect = thumbnail.getBoundingClientRect();

            if (thumbRect.left < galleryRect.left) {
                // Thumbnail is to the left of visible area
                this.gallery.scrollLeft -= (galleryRect.left - thumbRect.left + 10);
            } else if (thumbRect.right > galleryRect.right) {
                // Thumbnail is to the right of visible area
                this.gallery.scrollLeft += (thumbRect.right - galleryRect.right + 10);
            }
        }
    }

    slideGallery(direction) {
        const newIndex = this.currentIndex + direction;

        if (newIndex >= 0 && newIndex < this.thumbnails.length) {
            this.changeImage(newIndex);
        } else if (direction === 1 && newIndex >= this.thumbnails.length) {
            // Loop to first image
            this.changeImage(0);
        } else if (direction === -1 && newIndex < 0) {
            // Loop to last image
            this.changeImage(this.thumbnails.length - 1);
        }

        this.updateNavigationButtons();
    }

    updateNavigationButtons() {
        if (this.prevBtn && this.nextBtn) {
            this.prevBtn.disabled = this.currentIndex === 0;
            this.nextBtn.disabled = this.currentIndex === this.thumbnails.length - 1;
        }
    }

    setupKeyboardNavigation() {
        document.addEventListener('keydown', (e) => {
            // Only handle if not in an input field
            if (['INPUT', 'TEXTAREA'].includes(document.activeElement.tagName)) {
                return;
            }

            switch(e.key) {
                case 'ArrowLeft':
                    e.preventDefault();
                    this.slideGallery(-1);
                    break;
                case 'ArrowRight':
                    e.preventDefault();
                    this.slideGallery(1);
                    break;
                case 'Home':
                    e.preventDefault();
                    this.changeImage(0);
                    break;
                case 'End':
                    e.preventDefault();
                    this.changeImage(this.thumbnails.length - 1);
                    break;
            }
        });
    }

    setupThumbnailScroll() {
        if (this.gallery) {
            // Add scroll event listener to update current index
            this.gallery.addEventListener('scroll', () => {
                this.updateCurrentIndexFromScroll();
            });

            // Enable smooth scrolling
            this.gallery.style.scrollBehavior = 'smooth';
        }
    }

    updateCurrentIndexFromScroll() {
        if (!this.gallery || this.thumbnails.length === 0) return;

        const scrollLeft = this.gallery.scrollLeft;
        const itemWidth = this.thumbnails[0].offsetWidth + 12; // 12px for gap

        const approximateIndex = Math.round(scrollLeft / itemWidth);

        if (approximateIndex >= 0 && approximateIndex < this.thumbnails.length) {
            this.currentIndex = approximateIndex;
            this.updateActiveThumbnail(this.currentIndex);
            this.updateNavigationButtons();
        }
    }

    addHoverEffects(thumbnail) {
        thumbnail.style.transform = 'scale(1.05)';
        thumbnail.style.boxShadow = '0 4px 12px rgba(0, 0, 0, 0.15)';
    }

    removeHoverEffects(thumbnail) {
        if (!thumbnail.classList.contains('active')) {
            thumbnail.style.transform = 'scale(1)';
            thumbnail.style.boxShadow = 'none';
        }
    }

    hideNavigationButtons() {
        if (this.prevBtn && this.nextBtn) {
            this.prevBtn.style.display = 'none';
            this.nextBtn.style.display = 'none';
            this.gallery.style.justifyContent = 'center';
        }
    }

    updateUrlHash(index) {
        // Optional: Update URL hash for deep linking
        // history.replaceState(null, null, `#image-${index}`);
    }

    // Public method to change image by URL
    changeImageByUrl(imageUrl) {
        for (let i = 0; i < this.thumbnails.length; i++) {
            const thumbImg = this.thumbnails[i].querySelector('img');
            if (thumbImg.src === imageUrl) {
                this.changeImage(i);
                break;
            }
        }
    }
}

// Initialize gallery when DOM is ready
document.addEventListener('DOMContentLoaded', function() {
    // Check if gallery exists on page
    if (document.getElementById('gallery') && document.getElementById('mainImage')) {
        window.productGallery = new ProductGallery();

        // For debugging
        console.log('Product Gallery initialized with',
            document.querySelectorAll('.thumbnail-item').length, 'thumbnails');
    }

    // Add touch support for mobile
    setupTouchNavigation();
});

// Touch support for mobile devices
function setupTouchNavigation() {
    const gallery = document.getElementById('gallery');
    if (!gallery) return;

    let startX = 0;
    let scrollLeft = 0;

    gallery.addEventListener('touchstart', (e) => {
        startX = e.touches[0].pageX - gallery.offsetLeft;
        scrollLeft = gallery.scrollLeft;
    });

    gallery.addEventListener('touchmove', (e) => {
        if (!startX) return;

        const x = e.touches[0].pageX - gallery.offsetLeft;
        const walk = (x - startX) * 2; // Scroll speed multiplier
        gallery.scrollLeft = scrollLeft - walk;

        e.preventDefault();
    });
}

// Utility functions
function slideGallery(direction) {
    if (window.productGallery) {
        window.productGallery.slideGallery(direction);
    } else {
        // Fallback for older browsers
        const gallery = document.getElementById('gallery');
        if (gallery) {
            const scrollAmount = 20;
            gallery.scrollLeft += (direction * scrollAmount);
        }
    }
}

function changeImage(imageUrl, element) {
    if (window.productGallery) {
        window.productGallery.changeImageByUrl(imageUrl);
    } else {
        // Fallback implementation
        const mainImage = document.getElementById('mainImage');
        const thumbnails = document.querySelectorAll('.thumbnail-item');

        if (mainImage) {
            mainImage.style.opacity = '0';
            setTimeout(() => {
                mainImage.src = imageUrl;
                mainImage.style.opacity = '1';
            }, 20;
        }

        if (element) {
            thumbnails.forEach(thumb => {
                thumb.style.borderColor = 'transparent';
                thumb.classList.remove('active');
            });
            element.style.borderColor = '#667eea';
            element.classList.add('active');
        }
    }
}

