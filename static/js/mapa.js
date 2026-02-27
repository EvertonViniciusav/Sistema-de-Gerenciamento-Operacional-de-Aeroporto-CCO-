function abrirModal(local, numero, status, voo, aeronave) {
    document.getElementById("modal").style.display = "block";

    document.getElementById("modalLocal").innerText = local;
    document.getElementById("modalNumero").innerText = numero;
    document.getElementById("modalStatus").innerText = status;

    if (voo) {
        document.getElementById("modalVoo").style.display = "block";
        document.getElementById("modalVooNumero").innerText = voo;
        document.getElementById("modalAeronave").innerText = aeronave;
    } else {
        document.getElementById("modalVoo").style.display = "none";
    }
}

function fecharModal() {
    document.getElementById("modal").style.display = "none";
}

// ================= MAPA =================
async function carregarMapa() {
    const res = await fetch("/mapa/dados");
    const posicoes = await res.json();

    const mapa = document.getElementById("mapa");
    mapa.innerHTML = "";

    posicoes.forEach(p => {
        const div = document.createElement("div");
        div.className = `posicao ${p.status}`;

        div.innerHTML = `
            <strong>🗺️ ${p.local}</strong><br>
           📍 Posição ${p.numero}<br>
            ${p.voo ? `🗳️ ${p.voo}<br>✈️ ${p.aeronave}` : "✅ Livre"}
        `;

        div.onclick = () => abrirModal(
            p.local,
            p.numero,
            p.status,
            p.voo,
            p.aeronave
        );

        mapa.appendChild(div);
    });
}

// carrega ao abrir
carregarMapa();

// auto refresh a cada 10s
setInterval(carregarMapa, 10000);
