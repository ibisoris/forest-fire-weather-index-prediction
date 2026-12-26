const form = document.querySelector("form");
if (form) {
  const sample = document.querySelector("#sample");
  const clearResult = () => {
    document.querySelector("#response").replaceChildren();
    document.querySelector("#hint").hidden = false;
  };
  sample.hidden = false;
  sample.addEventListener("click", () => {
    for (const field of form.querySelectorAll("[data-example]")) {
      field.value = field.dataset.example;
      field.removeAttribute("aria-invalid");
    }
    clearResult();
    form.elements.Temperature.focus();
  });
  form.addEventListener("input", event => {
    event.target.removeAttribute("aria-invalid");
    clearResult();
  });
}
