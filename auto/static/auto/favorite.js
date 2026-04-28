function getFavorites() {
        const favorites = localStorage.getItem('favorites');
        return favorites ? JSON.parse(favorites) : [];
    }
    function saveFavorites(favorites) {
        localStorage.setItem('favorites', JSON.stringify(favorites));
    }
    function toggleFavorite(car) {
        let favorites = getFavorites();
        if (favorites.some(fav=>fav===car)){
            favorites=favorites.filter(fav=>fav!==car)
        }
        else{
            favorites.push(car)
        }
        saveFavorites(favorites)
        updateFavoriteButtonsUI()

    }
    function updateFavoriteButtonsUI() {
        const favorites = getFavorites();
        document.querySelectorAll('.car-display-favorite').forEach(button => {
            const car = JSON.parse(button.getAttribute('data-car'))
            if (favorites.some(fav=>fav===car)){
                button.classList.add('is-favorite');
            } else {
                button.classList.remove('is-favorite');
            }
        });
    }

    function addEvents(){
        updateFavoriteButtonsUI();
        document.querySelectorAll('.car-display-favorite').forEach(button => {
            button.addEventListener('click', (event)=>  {
                event.stopPropagation();
                event.preventDefault();
                const car = JSON.parse(button.getAttribute('data-car'))
                toggleFavorite(car, button);
            });
        });
    }

    document.addEventListener('DOMContentLoaded', () => {

        addEvents()
    })