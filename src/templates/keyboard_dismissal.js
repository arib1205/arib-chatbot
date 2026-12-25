<script>
(() => {
  const dismissKeyboard = () => {
    const blurActiveChatInput = () => {
      const chatInput = document.querySelector(
        '[data-testid="stChatInput"] textarea'
      );
      if (chatInput) {
        chatInput.blur();
      }
    };

    window.setTimeout(blurActiveChatInput, 0);
    window.requestAnimationFrame(blurActiveChatInput);
    window.setTimeout(blurActiveChatInput, 50);
    window.setTimeout(blurActiveChatInput, 200);
  };

  const isChatSubmitEvent = (event) => (
    event.target.closest?.('[data-testid="stChatInput"] button') ||
    (
      event.key === "Enter" &&
      !event.shiftKey &&
      event.target.closest?.('[data-testid="stChatInput"]')
    )
  );

  for (const eventName of ["click", "keydown"]) {
    document.addEventListener(eventName, (event) => {
      if (isChatSubmitEvent(event)) {
        dismissKeyboard();
      }
    }, true);
  }

  document.addEventListener("submit", (event) => {
    if (event.target.closest?.('[data-testid="stChatInput"]')) {
      dismissKeyboard();
    }
  }, true);
})();
</script>
