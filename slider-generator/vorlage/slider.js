// Slider-Steuerung. Erwartet das Array "images" ([{src: "...", alt: "..."}, ...]).
(function () {
    const slider = document.getElementById('slider');
    const container = slider.parentElement;
    const prevButton = document.getElementById('prevBtn');
    const nextButton = document.getElementById('nextBtn');
    const counter = document.getElementById('counter'); // optional
    const slides = [];
    let currentIndex = 0;

    // Dynamisches Erstellen der Bild-Slides
    images.forEach((image) => {
        const slide = document.createElement('div');
        slide.classList.add('slide');

        const img = document.createElement('img');
        img.src = image.src;
        img.alt = image.alt;
        img.draggable = false;

        slide.appendChild(img);
        slider.appendChild(slide);
        slides.push(slide);
    });

    // Zeigt den Slide mit dem angegebenen Index (bleibt am Anfang/Ende stehen)
    function showSlide(index) {
        const last = slides.length - 1;
        currentIndex = Math.max(0, Math.min(index, last));
        slider.style.transform = 'translateX(-' + (currentIndex * 100) + '%)';

        // Pfeile am ersten bzw. letzten Slide ausblenden
        prevButton.style.display = currentIndex <= 0 ? 'none' : 'block';
        nextButton.style.display = currentIndex >= last ? 'none' : 'block';

        slides.forEach((slide, i) => {
            slide.setAttribute('aria-hidden', i === currentIndex ? 'false' : 'true');
        });

        if (counter) {
            counter.textContent = slides.length ? (currentIndex + 1) + ' / ' + slides.length : '';
            counter.style.display = slides.length > 1 ? 'block' : 'none';
        }
    }

    function moveSlide(step) {
        showSlide(currentIndex + step);
    }

    prevButton.addEventListener('click', () => moveSlide(-1));
    nextButton.addEventListener('click', () => moveSlide(1));

    // Tastatur: Pfeiltasten blättern, Pos1/Ende springen zum ersten/letzten Slide
    document.addEventListener('keydown', (event) => {
        if (event.altKey || event.ctrlKey || event.metaKey) return;
        if (event.key === 'ArrowLeft') { moveSlide(-1); }
        else if (event.key === 'ArrowRight') { moveSlide(1); }
        else if (event.key === 'Home') { showSlide(0); }
        else if (event.key === 'End') { showSlide(slides.length - 1); }
        else { return; }
        event.preventDefault();
    });

    // Wischen auf Touch-Geräten
    let touchStartX = null;
    let touchStartY = null;
    container.addEventListener('touchstart', (event) => {
        if (event.touches.length !== 1) { touchStartX = null; return; }
        touchStartX = event.touches[0].clientX;
        touchStartY = event.touches[0].clientY;
    }, { passive: true });
    container.addEventListener('touchend', (event) => {
        if (touchStartX === null) return;
        const dx = event.changedTouches[0].clientX - touchStartX;
        const dy = event.changedTouches[0].clientY - touchStartY;
        touchStartX = null;
        if (Math.abs(dx) > 40 && Math.abs(dx) > Math.abs(dy) * 1.5) {
            moveSlide(dx < 0 ? 1 : -1);
        }
    }, { passive: true });

    showSlide(0);
})();
