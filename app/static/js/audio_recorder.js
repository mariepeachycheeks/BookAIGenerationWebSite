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

    // Récupérer le nom de la voix
    const voiceNameInput = document.getElementById('voiceName');
    const voiceName = voiceNameInput ? voiceNameInput.value.trim() : '';

    const formData = new FormData();
    formData.append("audio", audioBlob, `recording_${Date.now()}.wav`);
    formData.append("voice_name", voiceName || 'Ma voix');

    try {
        const response = await fetch("/upload_audio", {
            method: "POST",
            body: formData,
        });

        const result = await response.json();

        if (result.success) {
            confirmBtn.disabled = true;
            successMessage.classList.add('show');

            setTimeout(() => {
                successMessage.classList.remove('show');
                // Rediriger vers la page de gestion des voix après 2 secondes
                window.location.href = '/my_voices';
            }, 2000);
        } else {
            alert('Erreur lors de l\'enregistrement : ' + result.error);
        }
    } catch (error) {
        alert('Erreur de connexion au serveur');
        console.error('Upload error:', error);
    }
}
);
  

redoBtn.addEventListener("click", () => {
  audioPreview.style.display = "none";
  audioPreview.src = "";
  confirmBtn.disabled = true;
  redoBtn.disabled = true;
  console.log("🔁 Ready to re-record.");
});
