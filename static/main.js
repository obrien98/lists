        // automatically refresh when opening the app
        document.addEventListener(visibilitychange, () => {
            if (document.visibilityState === visible) {
                window.location.reload();
            }
        });

        // List dropdown functionality
        function toggleDropdown() {
            document
                .getElementById(list-dropdown)
                .classList.toggle(hidden);
        }
