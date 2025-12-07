console.log("✅ JS file loaded!");

document.addEventListener("DOMContentLoaded", () => {
    const pages = document.querySelectorAll(".page");
    const nextBtn = document.getElementById("nextBtn");
    const prevBtn = document.getElementById("prevBtn");
    const pageIndicator = document.getElementById("pageIndicator");
    const audioBtn = document.getElementById("audioBookBtn");
    const audioEl = document.getElementById("storyAudio");

    let pageData = [];
    let isPlaying = false;
    let currentPage = 0;
    let currentPagePlaying = 0;  // IMPORTANT: Variable manquante
    let playAudioPagesCount = 2; // How many pages we read
    let isFirstRun = true;
    let audioWasPaused = false;
    let currentPageAudioStoped = 0;
    let timestampAudioPause = 0;
    let totalPages = pages.length;
    let lastPage = totalPages - 1;
    console.log("total pages is " + totalPages);

    // Populate page data
    pages.forEach(function (page) {
        let textEl = page.querySelector(".page-text");
        let audioEl = page.querySelector(".audio_page");

        let text = "";
        let audio = "";

        if (textEl) {
            text = textEl.textContent;
        }


        if (audioEl) {
            audio = audioEl.textContent.trim();
        }
        pageData.push({
            text: text,
            audio: audio
        });

    })


    const lastPageContent = pages[lastPage];
    const textElLastPage = lastPageContent.querySelector(".page-text");
    const audioElLastPage = lastPageContent.querySelector(".audio_page");

    const textEmpty = !textElLastPage || !textElLastPage.textContent.trim();
    const audioEmpty = !audioElLastPage || !audioElLastPage.textContent.trim();
    if (textEmpty && audioEmpty) {
        lastPage = totalPages - 2;
    }


    // Set left/right classes
    pages.forEach((page, i) => page.classList.add((i + 1) % 2 ? 'left' : 'right'));


    // Audio helpers
    function playAudio(currentPage, timestamp = 0) {
        const audioSrc = pageData[currentPage]?.audio;


        audioEl.src = audioSrc;
        audioEl.currentTime = timestamp;
        audioEl.play();
        if (!audioSrc) {
            isPlaying = false;
            audioBtn.textContent = "🎧 Play Audiobook";
            audioBtn.classList.remove("playing");
            return;
        }
    }
    function pauseAudio(currentPage) {
        if (!audioEl.src) {
            isPlaying = false;
            audioBtn.textContent = "🎧 Play Audiobook";
            audioBtn.classList.remove("playing");
            return;
        }
        audioEl.pause();
        timestampAudioPause = audioEl.currentTime;
        console.log("current time pause is " + timestampAudioPause);
    }

    function audioHandler() {
        if (currentPagePlaying === currentPage) {
            console.log("i am in audiohandler and cp is" + currentPagePlaying);

            currentPagePlaying++;

            currentPageAudioStoped = currentPagePlaying;

            console.log("Changed page at which stopped to " + currentPageAudioStoped);
            playAudio(currentPagePlaying);
            if (currentPagePlaying >= lastPage) {
                isPlaying = false;
                audioBtn.textContent = "🎧 Play Audiobook";
                audioBtn.classList.remove("playing");
            }
        }


        else {
            goNext();
            console.log("i am in audiohandler i turn the page and cp is" + currentPagePlaying);

        }
    }

    // Update UI
    function updateBook(currentPagePlaying = currentPage, timestamp = 0.0) {
        pages.forEach((page, i) => {
            page.style.display = (i === currentPage || i === currentPage + 1) ? "block" : "none";
        });
        pageIndicator.textContent =
            `Page ${currentPage + 1}${pages[currentPage + 1] ? " - " + (currentPage + 2) : ""}`;
        prevBtn.disabled = currentPage === 0;
        nextBtn.disabled = currentPage >= pages.length - 2;

        if (isPlaying) {
            console.log("current page is" + currentPage);
            console.log("current page playing is" + currentPagePlaying);
            playAudio(currentPagePlaying, timestamp);
            currentPageAudioStoped = currentPagePlaying;
            console.log("Changed page at which stopped to " + currentPageAudioStoped);
            audioEl.addEventListener("ended", audioHandler);

        }


    }


    function goNext() {
        if (currentPage < pages.length - 2) {
            pages[currentPage + 1].classList.add('flipped');
            setTimeout(() => {
                pages[currentPage + 1].classList.remove('flipped');
                currentPage += 2;
                currentPagePlaying = currentPage;
                updateBook();
            }, 1000);
        }
    }

    function goPrev() {
        if (currentPage > 0) {
            pages[currentPage].classList.add('flipped');
            setTimeout(() => {
                pages[currentPage].classList.remove('flipped');
                pages[currentPage + 1]?.classList.remove('flipped');
                currentPage -= 2;
                currentPagePlaying = currentPage;
                updateBook();
            }, 1000);
        }
    }

    nextBtn.addEventListener("click", goNext);
    prevBtn.addEventListener("click", goPrev);

    // Audio button
    audioBtn.addEventListener("click", () => {
        isPlaying = !isPlaying;
        if (isPlaying) {
            audioBtn.textContent = "⏹ Stop Audiobook";
            audioBtn.classList.add("playing");
            if (isFirstRun) {
                currentPagePlaying = 0;
                updateBook();
                isFirstRun = false;
            }
            if (audioWasPaused) {
                audioWasPaused = false;
                currentPagePlaying = currentPageAudioStoped;
                currentPageAudioStoped.currentTime = timestampAudioPause;
                updateBook(currentPageAudioStoped, timestampAudioPause);
                console.log("Page at which will be played again " + currentPagePlaying);
            }


        } else {
            audioBtn.textContent = "🎧 Play Audiobook";
            audioBtn.classList.remove("playing");
            pauseAudio(currentPagePlaying);
            audioWasPaused = true;
            console.log("audioWasPaused " + audioWasPaused);
            console.log("Page at which stopped " + currentPageAudioStoped);
            //updateBook();
        }
    });

    // Initialize
    updateBook();

    const backgroundMusic = document.getElementById('backgroundMusic');
    const megaphoneBtn = document.querySelector('.megaphone-btn');

    // Set initial volume to 30%
    backgroundMusic.volume = 0.3;

    backgroundMusic.play().catch(err => {
        console.log('Autoplay blocked, waiting for user interaction');
        // Audio will start on first button click
    });
    // Toggle mute on button click
    megaphoneBtn.addEventListener('click', function() {
        if (backgroundMusic.volume > 0) {
            // Mute
            backgroundMusic.volume = 0;
            megaphoneBtn.classList.add('muted');
            megaphoneBtn.textContent = '🔇';
        } else {
            // Unmute
            backgroundMusic.volume = 0.3;
            megaphoneBtn.classList.remove('muted');
            megaphoneBtn.textContent = '🔊';
        }
});

});

