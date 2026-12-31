// Small JavaScript enhancement: confirm before submitting a checkout form.
document.addEventListener("DOMContentLoaded", () => {
  const checkoutForm = document.querySelector(".checkout-layout form");
  if (checkoutForm) {
    checkoutForm.addEventListener("submit", (event) => {
      if (!checkoutForm.reportValidity()) event.preventDefault();
    });
  }
});
