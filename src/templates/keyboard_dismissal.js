<script>
(() => {
  const isMobileDevice = () => (
    /Android|iPhone|iPad|iPod|Mobile/i.test(navigator.userAgent) ||
    window.matchMedia("(pointer: coarse)").matches
  );

  const updateChatInputFocus = () => {
    const chatInput = document.querySelector(
      '[data-testid="stChatInput"] textarea'
    );
    if (!chatInput) {
      return;
    }

    if (isMobileDevice()) {
      chatInput.blur();
    } else {
      chatInput.focus({ preventScroll: true });
    }
  };

  const handleChatSubmit = () => {
    window.setTimeout(updateChatInputFocus, 0);
    window.requestAnimationFrame(updateChatInputFocus);
    window.setTimeout(updateChatInputFocus, 50);
    window.setTimeout(updateChatInputFocus, 200);
  };

  const isChatSubmitEvent = (event) => (
    event.target.closest?.('[data-testid="stChatInput"] button') ||
    (
      event.key === "Enter" &&
      !event.shiftKey &&
      !event.isComposing &&
      event.target.closest?.('[data-testid="stChatInput"]')
    )
  );

  for (const eventName of ["click", "keydown"]) {
    document.addEventListener(eventName, (event) => {
      if (isChatSubmitEvent(event)) {
        handleChatSubmit();
      }
    }, true);
  }

  document.addEventListener("submit", (event) => {
    if (event.target.closest?.('[data-testid="stChatInput"]')) {
      handleChatSubmit();
    }
  }, true);
})();
</script>
