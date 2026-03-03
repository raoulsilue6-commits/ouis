 // Fermer le menu quand on clique ailleurs
        document.addEventListener('click', function(event) {
            const userDropdown = document.getElementById('userDropdown');
            const userBtn = document.querySelector('.user-btn');

            if (userDropdown && !event.target.closest('.user-menu-desktop')) {
                userDropdown.style.display = 'none';
            }
        });

        function toggleUserMenu() {
            const dropdown = document.getElementById('userDropdown');
            if (dropdown) {
                dropdown.style.display = dropdown.style.display === 'block' ? 'none' : 'block';
            }
        }

        function toggleMobileMenu() {
            const menu = document.getElementById('mobileMenu');
            if (menu) {
                const isOpen = menu.style.display === 'flex';
                menu.style.display = isOpen ? 'none' : 'flex';
                const hamburger = document.querySelector('.hamburger');
                if (hamburger) hamburger.setAttribute('aria-expanded', !isOpen);
            }
        }

        // Fermer le menu mobile quand on clique sur un lien
        document.querySelectorAll('.mobile-menu-item').forEach(item => {
            item.addEventListener('click', function() {
                document.getElementById('mobileMenu').style.display = 'none';
            });
        });
