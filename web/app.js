const input = document.getElementById("busqueda");
const sugerencias = document.getElementById("sugerencias");
const titulo = document.getElementById("titulo-recomendaciones");
const lista = document.getElementById("recomendaciones");

let temporizador;

input.addEventListener("input", () => {
  clearTimeout(temporizador);
  const texto = input.value.trim();
  if (texto.length < 2) {
    sugerencias.innerHTML = "";
    return;
  }
  temporizador = setTimeout(() => buscar(texto), 300);
});

input.addEventListener("keydown", (e) => {
  if (e.key === "Enter") {
    const primero = sugerencias.querySelector("li:not(.pista)");
    if (primero) primero.click();
  }
});

async function buscar(texto) {
  const respuesta = await fetch(`/search?name=${encodeURIComponent(texto)}`);
  const juegos = await respuesta.json();

  sugerencias.innerHTML = "";
  if (juegos.length === 0) return;

  const pista = document.createElement("li");
  pista.textContent = "Elige un juego para ver recomendaciones:";
  pista.className = "pista";
  sugerencias.appendChild(pista);

  for (const juego of juegos) {
    const li = document.createElement("li");
    li.textContent = juego.name;
    li.addEventListener("click", () => recomendar(juego));
    sugerencias.appendChild(li);
  }
}

async function recomendar(juego) {
  sugerencias.innerHTML = "";
  input.value = juego.name;

  const respuesta = await fetch(`/recommend-ml/${juego.id}`);
  lista.innerHTML = "";

  if (!respuesta.ok) {
    titulo.textContent = "No hay recomendaciones para este juego";
    return;
  }

  const recomendados = await respuesta.json();
  titulo.textContent = `Si te gustó ${juego.name}, prueba:`;
  for (const r of recomendados) {
    const li = document.createElement("li");
    li.textContent = r.name;
    lista.appendChild(li);
  }
}