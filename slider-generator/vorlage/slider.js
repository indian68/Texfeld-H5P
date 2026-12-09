// Slider-Steuerung. Erwartet das Array "images" ([{src: "...", alt: "...", titel: "..."}, ...]).
// "titel" erscheint im Inhaltsverzeichnis, "alt" ist die Bildbeschreibung für Screenreader.
(function () {
    const slider = document.getElementById('slider');
    const container = slider.parentElement;
    const prevButton = document.getElementById('prevBtn');
    const nextButton = document.getElementById('nextBtn');
    const counter = document.getElementById('counter'); // optional
    const slides = [];
    let currentIndex = 0;

    function titelVon(image, i) {
        return image.titel || image.alt || ('Lernkarte ' + (i + 1));
    }

    // Dynamisches Erstellen der Bild-Slides
    images.forEach((image, i) => {
        const slide = document.createElement('div');
        slide.classList.add('slide');

        const img = document.createElement('img');
        img.src = image.src;
        img.alt = image.alt || image.titel || '';
        img.draggable = false;

        slide.appendChild(img);
        slider.appendChild(slide);
        slides.push(slide);
    });

    // ---------- Inhaltsverzeichnis (optional) ----------

    const toc = document.getElementById('toc');
    const tocButton = document.getElementById('tocBtn');
    const tocBackdrop = document.getElementById('tocBackdrop');
    const tocItems = [];
    let tocOpen = false;

    if (toc && tocButton) {
        const list = toc.querySelector('.toc-list');
        const search = toc.querySelector('.toc-search');
        const empty = toc.querySelector('.toc-empty');

        images.forEach((image, i) => {
            const li = document.createElement('li');
            const item = document.createElement('button');
            item.type = 'button';
            item.className = 'toc-item';

            const nr = document.createElement('span');
            nr.className = 'toc-nr';
            nr.textContent = (i + 1) + '.';

            const thumb = document.createElement('img');
            thumb.className = 'toc-thumb';
            thumb.src = image.src;
            thumb.alt = '';
            thumb.loading = 'lazy';
            thumb.draggable = false;

            const label = document.createElement('span');
            label.className = 'toc-label';
            label.textContent = titelVon(image, i);

            item.append(nr, thumb, label);
            item.addEventListener('click', () => {
                showSlide(i);
                closeToc();
            });
            li.appendChild(item);
            list.appendChild(li);
            tocItems.push({ li, item, text: ((i + 1) + ' ' + titelVon(image, i)).toLowerCase() });
        });

        // Suchfeld nur bei vielen Lernkarten
        if (images.length <= 8) search.hidden = true;
        search.addEventListener('input', () => {
            const words = search.value.toLowerCase().split(/\s+/).filter(Boolean);
            let visible = 0;
            tocItems.forEach((entry) => {
                const hit = words.every((w) => entry.text.includes(w));
                entry.li.hidden = !hit;
                if (hit) visible++;
            });
            empty.hidden = visible > 0;
        });

        tocButton.addEventListener('click', () => (tocOpen ? closeToc() : openToc()));
        toc.querySelector('.toc-close').addEventListener('click', closeToc);
        if (tocBackdrop) tocBackdrop.addEventListener('click', closeToc);
    } else if (tocButton) {
        tocButton.hidden = true;
    }

    function openToc() {
        tocOpen = true;
        container.classList.add('toc-open');
        tocButton.setAttribute('aria-expanded', 'true');
        toc.removeAttribute('inert');
        toc.setAttribute('aria-hidden', 'false');
        const current = tocItems[currentIndex];
        if (current) {
            current.li.scrollIntoView({ block: 'nearest' });
            current.item.focus({ preventScroll: true });
        }
    }

    function closeToc() {
        if (!tocOpen) return;
        tocOpen = false;
        container.classList.remove('toc-open');
        tocButton.setAttribute('aria-expanded', 'false');
        toc.setAttribute('inert', '');
        toc.setAttribute('aria-hidden', 'true');
        tocButton.focus({ preventScroll: true });
    }

    // Pfeil hoch/runter bewegt sich durch die sichtbaren Einträge
    function moveTocFocus(step) {
        const visible = tocItems.filter((e) => !e.li.hidden);
        if (!visible.length) return;
        let pos = visible.findIndex((e) => e.item === document.activeElement);
        pos = pos < 0 ? (step > 0 ? 0 : visible.length - 1) : Math.max(0, Math.min(visible.length - 1, pos + step));
        visible[pos].item.focus();
    }

    // ---------- Blättern ----------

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
        tocItems.forEach((entry, i) => {
            if (i === currentIndex) entry.item.setAttribute('aria-current', 'true');
            else entry.item.removeAttribute('aria-current');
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
        if (tocOpen) {
            if (event.key === 'Escape') { closeToc(); }
            else if (event.key === 'ArrowDown') { moveTocFocus(1); }
            else if (event.key === 'ArrowUp') { moveTocFocus(-1); }
            else { return; }
            event.preventDefault();
            return;
        }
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
        if (tocOpen || event.touches.length !== 1) { touchStartX = null; return; }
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

    // ---------- ALT-Text als Tooltip (optional, nur mit Maus) ----------

    const tooltip = document.getElementById('altTooltip');
    if (tooltip && window.matchMedia && window.matchMedia('(hover: hover)').matches) {
        let timer = null;
        let shownFor = -1;

        // Liegt der Mauszeiger auf dem sichtbaren Bild (nicht auf dem weißen Rand)?
        function aufBild(img, x, y) {
            const r = img.getBoundingClientRect();
            const nw = img.naturalWidth, nh = img.naturalHeight;
            if (!nw || !nh) return false;
            const scale = Math.min(r.width / nw, r.height / nh);
            const w = nw * scale, h = nh * scale;
            const left = r.left + (r.width - w) / 2, top = r.top + (r.height - h) / 2;
            return x >= left && x <= left + w && y >= top && y <= top + h;
        }

        function verstecken() {
            clearTimeout(timer);
            timer = null;
            shownFor = -1;
            tooltip.classList.remove('sichtbar');
        }

        function platzieren(x, y) {
            const box = container.getBoundingClientRect();
            const tw = tooltip.offsetWidth, th = tooltip.offsetHeight;
            let left = x - box.left + 14;
            let top = y - box.top + 18;
            if (left + tw > box.width - 8) left = x - box.left - tw - 14;
            if (top + th > box.height - 8) top = y - box.top - th - 14;
            tooltip.style.transform = 'translate(' + Math.max(8, left) + 'px, ' + Math.max(8, top) + 'px)';
        }

        container.addEventListener('mousemove', (event) => {
            const img = slides[currentIndex] && slides[currentIndex].querySelector('img');
            const text = images[currentIndex] ? (images[currentIndex].alt || images[currentIndex].titel || '') : '';
            if (tocOpen || !img || !text || event.target !== img || !aufBild(img, event.clientX, event.clientY)) {
                verstecken();
                return;
            }
            if (shownFor === currentIndex) {
                platzieren(event.clientX, event.clientY);
                return;
            }
            const x = event.clientX, y = event.clientY;
            clearTimeout(timer);
            timer = setTimeout(() => {
                tooltip.textContent = text;
                shownFor = currentIndex;
                platzieren(x, y);
                tooltip.classList.add('sichtbar');
            }, 400);
        });
        container.addEventListener('mouseleave', verstecken);
        container.addEventListener('mousedown', verstecken);
        document.addEventListener('keydown', verstecken);
        slider.addEventListener('transitionstart', verstecken);
    }

    // Für die Vorschau im Slider-Generator
    window.zeigeLernkarte = showSlide;

    showSlide(0);
})();
