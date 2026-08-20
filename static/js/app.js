(function animateFavicon() {
  const frameCount = 27,
    frameDelay = 110;
  let frame = 0;
  let icon = document.querySelector('link[rel="icon"]');
  if (!icon) {
    icon = document.createElement("link");
    icon.rel = "icon";
    icon.type = "image/png";
    document.head.append(icon);
  }
  setInterval(() => {
    icon.href = `/static/favicon_frames/frame${frame}.png?v=${frame}`;
    frame = (frame + 1) % frameCount;
  }, frameDelay);
})();
const chatForm = document.getElementById("chatForm"),
  userInput = document.getElementById("userInput"),
  chatContainer = document.getElementById("chatContainer"),
  sendBtn = document.getElementById("sendBtn"),
  clearBtn = document.getElementById("clearBtn");
const converter = new showdown.Converter({
  tables: true,
  simplifiedAutoLink: true,
  strikethrough: true,
  tasklists: true,
  openLinksInNewWindow: true,
});
function intro() {
  if (!window.gsap || matchMedia("(prefers-reduced-motion: reduce)").matches)
    return;
  gsap
    .timeline()
    .from(".sidebar", { x: -18, opacity: 0, duration: 0.6, ease: "power3.out" })
    .from(
      ".topbar>*",
      { y: 16, opacity: 0, stagger: 0.1, duration: 0.55 },
      "-.25",
    )
    .from(
      ".kicker,.welcome-panel h2,.welcome-panel>p",
      { y: 22, opacity: 0, stagger: 0.1, duration: 0.6 },
      "-.2",
    )
    .from(
      ".suggestions button",
      { y: 18, opacity: 0, stagger: 0.1, duration: 0.45 },
      "-.25",
    );
}
function resize() {
  userInput.style.height = "auto";
  userInput.style.height = Math.min(userInput.scrollHeight, 128) + "px";
}
userInput.addEventListener("input", resize);
userInput.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    chatForm.requestSubmit();
  }
});
chatForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  const message = userInput.value.trim();
  if (!message) return;
  const welcome = document.getElementById("welcomeMsg");
  if (welcome) {
    if (window.gsap)
      gsap.to(welcome, {
        opacity: 0,
        y: -8,
        duration: 0.2,
        onComplete: () => welcome.remove(),
      });
    else welcome.remove();
  }
  addMessage(message, "user");
  userInput.value = "";
  resize();
  sendBtn.disabled = true;
  const typing = showTyping();
  try {
    const res = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message }),
      }),
      data = await res.json();
    typing.remove();
    if (!res.ok) throw Error(data.error || "Something went wrong");
    addMessage(data.response, "assistant");
  } catch (err) {
    typing.remove();
    addMessage(
      "### I couldn’t complete that search\n" +
        (err.message || "Please check your connection and try again."),
      "assistant",
      true,
    );
  } finally {
    sendBtn.disabled = false;
    userInput.focus();
  }
});
document.querySelectorAll("[data-suggestion]").forEach((b) =>
  b.addEventListener("click", () => {
    userInput.value = b.dataset.suggestion;
    resize();
    chatForm.requestSubmit();
  }),
);
document.querySelectorAll(".genre-list li").forEach((li) =>
  li.addEventListener("click", () => {
    userInput.value = `Suggest me the best ${li.textContent} books.`;
    resize();
    chatForm.requestSubmit();
  }),
);
function avatar(role) {
  return role === "user"
    ? '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>'
    : '<img src="/static/favicon.gif" alt="BookWise AI">';
}
function addMessage(text, role, error = false) {
  const el = document.createElement("article");
  el.className = "message " + role + "-message";
  const content = document.createElement("div");
  content.className = "message-content";
  const meta = document.createElement("div");
  meta.className = "message-meta";
  meta.textContent = role === "user" ? "You" : "BookWise AI · Curated response";
  const bubble = document.createElement("div");
  bubble.className = "message-bubble";
  if (role === "user") bubble.textContent = text;
  else
    try {
      bubble.innerHTML = DOMPurify.sanitize(converter.makeHtml(text));
    } catch {
      bubble.textContent = text;
    }
  content.append(meta, bubble);
  if (role === "assistant" && !error) {
    const actions = document.createElement("div");
    actions.className = "response-actions";
    actions.innerHTML =
      '<button class="response-action" type="button">Copy response</button><span>·</span><span>AI curated</span>';
    actions.querySelector("button").onclick = async (ev) => {
      try {
        await navigator.clipboard.writeText(text);
        ev.currentTarget.textContent = "Copied";
        ev.currentTarget.classList.add("copied");
        setTimeout(() => {
          ev.currentTarget.textContent = "Copy response";
          ev.currentTarget.classList.remove("copied");
        }, 1500);
      } catch {}
    };
    content.append(actions);
  }
  const icon = document.createElement("div");
  icon.className = "message-avatar";
  icon.innerHTML = avatar(role);
  el.append(icon, content);
  chatContainer.append(el);
  scroll();
  if (window.gsap)
    gsap.from(el, { opacity: 0, y: 12, duration: 0.35, ease: "power2.out" });
}
function showTyping() {
  const el = document.createElement("article");
  el.className = "message assistant-message";
  el.innerHTML =
    '<div class="message-avatar">' +
    avatar("assistant") +
    '</div><div class="message-content"><div class="message-meta">BookWise AI · Searching the shelves</div><div class="message-bubble"><div class="typing-indicator"><span></span><span></span><span></span><span class="typing-label">Finding the right fit</span></div></div></div>';
  chatContainer.append(el);
  scroll();
  return el;
}
function scroll() {
  requestAnimationFrame(() =>
    chatContainer.scrollTo({
      top: chatContainer.scrollHeight,
      behavior: "smooth",
    }),
  );
}
clearBtn.onclick = async () => {
  clearBtn.disabled = true;
  try {
    await fetch("/api/clear", { method: "POST" });
  } finally {
    location.reload();
  }
};
addEventListener("load", () => {
  intro();
  userInput.focus();
});
