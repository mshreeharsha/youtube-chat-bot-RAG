const chatLog = document.getElementById("chat-log");
const input = document.getElementById("user-input");
const sendBtn = document.getElementById("send-btn");

async function appendMessage(sender, text) {
  const msg = document.createElement("div");
  msg.classList.add("message", sender);
  msg.textContent = text;
  chatLog.appendChild(msg);
  chatLog.scrollTop = chatLog.scrollHeight;

  // Save updated chat to chrome.storage
  saveChat();
}

const getUrl = async()=>{
  let [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  return tab.url
}


const getYouTubeVideoId = (url)=>{
    try {
    const urlObj = new URL(url);
    // For standard YouTube watch URLs
    if (urlObj.hostname.includes("youtube.com") && urlObj.searchParams.has("v")) {
      return urlObj.searchParams.get("v");
    }

    // For short URLs like youtu.be/VIDEOID
    if (urlObj.hostname.includes("youtu.be")) {
      return urlObj.pathname.substring(1); // remove leading '/'
    }

    return null;
  } catch (e) {
    console.error("Invalid URL:", e);
    return null;
  }
}

document.addEventListener("DOMContentLoaded",async()=>{
  const loadingDiv = document.getElementById("loading");
  const chatContainer = document.querySelector(".chat-input-container");
  try {
    loadingDiv.style.display = "block"
    chatContainer.style.display = "none"
    loadChat()
    url = await getUrl()
    const videoId = getYouTubeVideoId(url);
    if(videoId==null){
      loadingDiv.style.color = "red"
      loadingDiv.style.fontWeight = "bold";
      loadingDiv.textContent = "The Extension works only for Youtube videos!!!"
      return
    }
    const response = await fetch("http://localhost:5000/initialize", {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({
        video_id: videoId
      })
    });

    if (!response.ok) throw new Error("Error in Initializing setup");

    loadingDiv.style.display = "none";
    chatContainer.style.display = "block";
  } catch (error) {
    appendMessage("bot", "⚠️ Unable to connect to backend.");
    console.error(error);
  }
});

// Send button click handler
sendBtn.addEventListener("click", async () => {
  const userText = input.value.trim();
  if (!userText) return;

  appendMessage("user", userText);
  input.value = "";

    const typingDiv = document.createElement("div");
    typingDiv.classList.add("message", "bot");
    typingDiv.innerHTML = `
      <div class="typing-indicator">
        <span></span><span></span><span></span>
      </div>
    `;
    chatLog.appendChild(typingDiv);

  try {
    const response = await fetch("http://localhost:5000/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: userText }),
    });
    typingDiv.remove();

    if (!response.ok) throw new Error("Server error");

    const data = await response.json();
    appendMessage("bot", data.reply);
    chatLog.scrollTop = chatLog.scrollHeight;

  } catch (error) {
    appendMessage("bot", "⚠️ Unable to connect to backend.");
    console.error(error);
  }
});

// Save chat history to Chrome storage
async function saveChat() {
  url = await getUrl()
  const videoId = getYouTubeVideoId(url);
  if (!videoId) return;
  const messages = [...chatLog.children].map(msg => ({
    sender: msg.classList.contains("user") ? "user" : "bot",
    text: msg.textContent
  }));

  const storageKey = `chatHistory_${videoId}`;
  chrome.storage.local.set({ [storageKey]: messages }, () => {
    if (chrome.runtime.lastError) {
      console.error("Storage set failed:", chrome.runtime.lastError);
    } else {
      console.log("Saved successfully under key:", storageKey);
    }
  });
}

// Load chat history from Chrome storage
async function loadChat() {
  url = await getUrl()
  const videoId = getYouTubeVideoId(url);
  if (!videoId) return;
  const storageKey = `chatHistory_${videoId}`;
  chrome.storage.local.get(storageKey, (data) => {
    if (data[storageKey]) {
      data[storageKey].forEach(msg => {
        const div = document.createElement("div");
        div.classList.add("message", msg.sender);
        div.textContent = msg.text;
        chatLog.appendChild(div);
      });
      chatLog.scrollTop = chatLog.scrollHeight;
    }
  });
}
