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
    let playAudioPagesCount = 2; // How many pages we read
    let isFirstRun = true;
    let audioWasPaused = false;
    let timestampAudioPause = 0;
    //let currentPagePlaying = currentPage;

    // Populate page data
    pages.forEach(function(page){
        let textEl =  page.querySelector(".page-text");
        let audioEl = page.querySelector(".audio_page");

        let text = "";
        let audio = "";

        if (textEl)
        {
            text = textEl.textContent;
        }

        if (audioEl)
        {
            audio = audioEl.textContent.trim();
        }
        pageData.push({
            text: text,
            audio: audio
        });

    }) 
    // Set left/right classes
    pages.forEach((page, i) => page.classList.add((i + 1) % 2 ? 'left' : 'right'));

    // Add audio end event listener
    /*audioEl.addEventListener("ended", function(){
        //audioEl.currentTime = 0;
        if(playAudioPagesCount == 2 && currentPage && currentPage % 2 == 0){
            isPlaying = false;

            audioBtn.textContent = "🎧 Play Audiobook";
            audioBtn.classList.remove("playing");
        }
        else{
            //currentPage = currentPage + 1;
            //updateBook();
        }
   });*/

    // Audio helpers
    function playAudio(currentPage) {
        const audioSrc = pageData[currentPage]?.audio;
        if (!audioSrc) return;
    
        audioEl.src = audioSrc;
        audioEl.play();
    }
    function pauseAudio(currentPage) {
        audioEl.src = pageData[currentPage]?.audio;
        if (!audioEl.src) return;
        audioEl.pause();
    }

    // Update UI
    function updateBook() {
        pages.forEach((page, i) => {
            page.style.display = (i === currentPage || i === currentPage + 1) ? "block" : "none";
        });
        pageIndicator.textContent =
            `Page ${currentPage + 1}${pages[currentPage + 1] ? " - " + (currentPage + 2) : ""}`;
        prevBtn.disabled = currentPage === 0;
        nextBtn.disabled = currentPage >= pages.length - 2;

        
        
        function audioHandler(){
            if (currentPagePlaying === currentPage){
                console.log("i am in audiohandler and cp is" + currentPage);
                currentPagePlaying++;
                playAudio(currentPagePlaying);
            }

            else{
                goNext();
                console.log("i am in audiohandler i turn the page and cp is" + currentPage);
                //currentPagePlaying = currentPage;
                //playAudio(currentPagePlaying);
            }
        }
        if (isPlaying){
            currentPagePlaying = currentPage;
            console.log("current page is" + currentPage);
            console.log("current page playing is" + currentPagePlaying);
            playAudio(currentPagePlaying);   
            //audioEl.onended = null;
            audioEl.addEventListener("ended",audioHandler) ;            
        }
       // }

        }
        
       // if(!isFirstRun){
        //playAudio();
        // }
        
        // isFirstRun = false;
    

    // Next/Prev page
    function goNext() {
        if (currentPage < pages.length - 2) {
            pages[currentPage + 1].classList.add('flipped');
            setTimeout(() => {
                pages[currentPage + 1].classList.remove('flipped');
                currentPage += 2;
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
            if (isFirstRun){
                currentPagePlaying = 0;
                updateBook();
                isFirstRun=false;
            }
            if (audioWasPaused){
                if (currentPage%2==1){currentPage--;}
                audioWasPaused = false;
                updateBook();
            }


        } else {
            audioBtn.textContent = "🎧 Play Audiobook";
            audioBtn.classList.remove("playing");
            pauseAudio(currentPagePlaying);
            audioWasPaused = true;
            console.log("audioWasPaused " + audioWasPaused);
            //updateBook();
        }
    });

    function playingAudioBook(){
        audioBtn.addEventListener("click", () => {
            isPlaying = !isPlaying;
           
        });
        if (isPlaying) {
            
            playAudio();
            audioBtn.textContent = "⏹ Stop Audiobook";
            audioBtn.classList.add("playing");
            // audioEl.onended = () => {
            //     if (pairAudioIndex <= currentPage + 1 && pairAudioIndex < pageData.length) {
            //         playPairAudio();
            //     }
            // };
        } else {
            pauseAudio();
            audioBtn.textContent = "🎧 Play Audiobook";
            audioBtn.classList.remove("playing");
        }
    }
   
    // Initialize
    updateBook();



});

