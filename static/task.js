let page = 1;
let hasCritique = false;

const questions = document.getElementsByClassName("questions")
const titles = [document.getElementById("title").textContent, "See video", "Discussion", "Summary of discussion", "Critique from ChatGPT", "Revise answers"]

for (let i = 0; i < questions.length; i++) {
    questions[i].innerHTML = questions[i].textContent.replaceAll("\n", "<br>")
}

function delist(old)
{
    document.getElementById(old).hidden = true;
    document.getElementById("btn" + old).classList.remove("picked");
}

async function moveTo(point)
{
    if (point == "up") {
        if (page > 5) return "cheat";
        delist(page);
        page++;
    } else if (point == "down") {
        if (page < 2) return "cheat";
        delist(page);
        page--;
    } else if (typeof(page) == "number") {
        delist(page);
        page = point;
    }

    document.getElementById(page).hidden = false;
    document.getElementById("btn" + page).classList.add("picked");
    document.getElementById("title").textContent = titles[page - 1];

    if (page == 5 && hasCritique == false) {
        let response = await fetch("/critique", {
            method: "POST",
            headers: { "Content-Type": "application/json" }, // <- this is required
            body: JSON.stringify({ summary: document.getElementById("summary").value })
        });
        
        const result = await response.json();

        document.getElementById("critique").textContent = result["critique"];
        hasCritique = true;

        document.getElementById("loading").remove();
    }
}

let mediaStream;
let mediaRecorder;
let recordedChunks = [];
let recordedBlob;

const recordButton = document.getElementById("record");
const liveVideo = document.getElementById("live")
const submissionForm = document.getElementById("form")

async function recording()
{
    recordedBlob = null;
    recordedChunks = [];
    recordButton.onclick = stop;
    recordButton.textContent = "Stop";

    try {
        mediaStream = await navigator.mediaDevices.getUserMedia({video: true, audio: true});
        liveVideo.srcObject = mediaStream;

        let options = {mimeType: "video/webm; codecs=vp8,opus"};

        if (!MediaRecorder.isTypeSupported(options.mimeType)) {
            options = {mimeType: "video/webm"};
            if (!MediaRecorder.isTypeSupported(options.mimeType)) {
                console.log("No supported type for mediarecorder");

                if (mediaStream) {
                    mediaStream.getTracks().forEach((track) => track.stop());
                    liveVideo.srcObject = null;
                }

                return
            }
        }

        mediaRecorder = new MediaRecorder(mediaStream, options);

        mediaRecorder.ondataavailable = (event) => {
            if (event.data.size > 0) {
                recordedChunks.push(event.data)
            }
        };

        mediaRecorder.onstop = () => {
            recordedBlob = new Blob(recordedChunks, {type: options.mimeType})

            if (mediaStream) {
                mediaStream.getTracks().forEach((track) => track.stop());
                liveVideo.srcObject = null;
            }
        };

        mediaRecorder.onerror = (event) => {
            console.error("Mediarecorder error: ", event.error);

            if (mediaStream) {
                mediaStream.getTracks().forEach((track) => track.stop());
                liveVideo.srcObject = null;
            }
        };

        mediaRecorder.start();
    } catch (error) {
        console.error("Error accessing devices: ", error);
    }
};

function stop()
{
    if (mediaRecorder && mediaRecorder.state !== "inactive") {
        mediaRecorder.stop();
    } else {
        if (mediaStream) {
            mediaStream.getTracks().forEach((track) => track.stop());
            liveVideo.srcObject = null;
        }
    }

    recordButton.onclick = recording;
    recordButton.textContent = "Rerecord"
}

submissionForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    if (recordedBlob || document.getElementById("upload").value) {
        const formData = new FormData();
    
        if (recordedBlob) {
            formData.append("video", recordedBlob, "user-recording.webm");
        } else {
            formData.append("video", document.getElementById("upload").files[0], "user-recording.webm");
        }

        formData.append("summary", document.getElementById("summary").value);
        formData.append("finals", document.getElementById("finals").value);
    
        const response = await fetch(submissionForm.action, {
            method: submissionForm.method,
            body: formData
        });
    
    
        const result = await response.json();
        window.location.href = result.redirect;
    } else {
        document.getElementById("error").textContent = "You need to attach or record the video discussion";

        setTimeout(() => document.getElementById("error").textContent = "", 5000)
    }
})