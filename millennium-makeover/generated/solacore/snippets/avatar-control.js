/**
 * Controllo dell'avatar Station AI.
 * Presuppone che l'SVG sia incorporato inline nel documento HTML.
 */
const AVATAR_EXPRESSIONS = [
  "neutral", "attentive", "positive", "confused",
  "defeat",
  "concerned", "serious", "alarm", "satisfied"
];

const AVATAR_MODES = ["standby", "listening", "speaking"];

function setAvatarExpression(name, root = document) {
  if (!AVATAR_EXPRESSIONS.includes(name)) {
    throw new Error(`Espressione non riconosciuta: ${name}`);
  }

  const avatar = root.querySelector("#avatar");
  if (!avatar) throw new Error("Elemento #avatar non trovato.");

  AVATAR_EXPRESSIONS.forEach(value =>
    avatar.classList.remove(`expr-${value}`)
  );
  avatar.classList.add(`expr-${name}`);
}

function setAvatarMode(name, root = document) {
  if (!AVATAR_MODES.includes(name)) {
    throw new Error(`Modalità non riconosciuta: ${name}`);
  }

  const avatar = root.querySelector("#avatar");
  if (!avatar) throw new Error("Elemento #avatar non trovato.");

  AVATAR_MODES.forEach(value =>
    avatar.classList.remove(`mode-${value}`)
  );
  avatar.classList.add(`mode-${name}`);
}

function setAvatarState({ expression, mode }, root = document) {
  if (expression) setAvatarExpression(expression, root);
  if (mode) setAvatarMode(mode, root);
}

// Esempi:
// setAvatarState({ expression: "attentive", mode: "listening" });
// setAvatarState({ expression: "positive", mode: "speaking" });
// setAvatarState({ expression: "alarm", mode: "standby" });
