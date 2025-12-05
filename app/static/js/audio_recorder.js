console.log("✅ Recorder JS loaded");

let mediaRecorder;
let audioChunks = [];
let audioBlob;
let audioUrl;
let stream;

const startBtn = document.getElementById("startBtn");
const stopBtn = document.getElementById("stopBtn");
const confirmBtn = document.getElementById("confirmBtn");
const redoBtn = document.getElementById("redoBtn");
const audioPreview = document.getElementById("audioPreview");
const successMessage = document.getElementById('successMessage');


startBtn.addEventListener("click", async () => {
  try {
    stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    mediaRecorder = new MediaRecorder(stream);
    audioChunks = [];

    mediaRecorder.ondataavailable = (event) => {
      audioChunks.push(event.data);
    };

    mediaRecorder.onstop = () => {
      audioBlob = new Blob(audioChunks, { type: "audio/wav" });
      audioUrl = URL.createObjectURL(audioBlob);
      audioPreview.src = audioUrl;
      audioPreview.style.display = "block";

      confirmBtn.disabled = false;
      redoBtn.disabled = false;
      console.log("Recording ready for preview.");

      // Stop mic access
      stream.getTracks().forEach(track => track.stop());
    };

    mediaRecorder.start();
    console.log("🎙️ Recording started...");

    startBtn.disabled = true;
    stopBtn.disabled = false;
    confirmBtn.disabled = true;
    redoBtn.disabled = true;
  } catch (error) {
    alert("Microphone access is required for recording.");
  }
});

stopBtn.addEventListener("click", () => {
  if (mediaRecorder && mediaRecorder.state === "recording") {
    mediaRecorder.stop();
    startBtn.disabled = false;
    stopBtn.disabled = true;
    console.log("🛑 Recording stopped.");
  }
});

confirmBtn.addEventListener("click", async () => {
    if (!audioBlob) return;
  
    const formData = new FormData();
    formData.append("audio", audioBlob, `recording_${Date.now()}.wav`);
  
 
    const response = await fetch("/upload_audio", {
        method: "POST",
        body: formData,
      });
    
    confirmBtn.disabled = true;
    successMessage.classList.add('show'); 

    setTimeout(() => {
        successMessage.classList.remove('show');
    }, 3000);

}
);
  

redoBtn.addEventListener("click", () => {
  audioPreview.style.display = "none";
  audioPreview.src = "";
  confirmBtn.disabled = true;
  redoBtn.disabled = true;
  console.log("🔁 Ready to re-record.");
});
