// ================= MODAIS =================
function abrirModal(id) {
    document.getElementById(id).style.display = "block";

    if (id === "modalLocais") carregarLocais();
    if (id === "modalPosicoes") carregarPosicoes();
    if (id === "modalAeronaves") carregarAeronaves();
    if (id === "modalCompatibilidade") carregarCompatibilidade();
    if (id === "modalVoos") {
        carregarAeronavesSelect();
        carregarVoos();
    }
}

function fecharModal(id) {
    document.getElementById(id).style.display = "none";
}

// ================= HORA =================
function atualizarHora() {
    const agora = new Date();
    document.getElementById("hora").innerText =
        agora.toLocaleDateString("pt-BR") + " - " +
        agora.toLocaleTimeString("pt-BR");
}
setInterval(atualizarHora, 1000);
atualizarHora();

// ================= LOCAIS =================
function carregarLocais() {
    fetch("/admin/locais")
        .then(r => r.json())
        .then(dados => {
            const ul = document.getElementById("listaLocais");
            const select = document.getElementById("posicaoLocal");

            ul.innerHTML = "";
            select.innerHTML = "";

            dados.forEach(l => {
                ul.innerHTML += `<li>${l.nome}</li>`;
                select.innerHTML += `<option value="${l.id}">${l.nome}</option>`;
            });
        });
}

function cadastrarLocal() {
    const nome = document.getElementById("localNome").value;

    fetch("/admin/locais", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({ nome })
    }).then(() => {
        document.getElementById("localNome").value = "";
        carregarLocais();
    });
}

// ================= POSIÇÕES =================
function carregarPosicoes() {
    fetch("/admin/posicoes")
        .then(r => r.json())
        .then(dados => {
            const ul = document.getElementById("listaPosicoes");
            ul.innerHTML = "";

            dados.forEach(p => {
                ul.innerHTML += `<li>${p.local} - ${p.numero} (${p.status})</li>`;
            });
        });

    carregarLocais();
}

function cadastrarPosicao() {
    const numero = document.getElementById("posicaoNumero").value;
    const local_id = document.getElementById("posicaoLocal").value;

    fetch("/admin/posicoes", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({ numero, local_id })
    }).then(() => {
        document.getElementById("posicaoNumero").value = "";
        carregarPosicoes();
    });
}

// ================= AERONAVES =================
function carregarAeronaves() {
    fetch("/admin/aeronaves")
        .then(r => r.json())
        .then(dados => {
            const ul = document.getElementById("listaAeronaves");
            ul.innerHTML = "";

            dados.forEach(a => {
                ul.innerHTML += `<li>${a.nome}</li>`;
            });
        });
}

function cadastrarAeronave() {
    const nome = document.getElementById("aeronaveNome").value;

    fetch("/admin/aeronaves", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({ nome })
    }).then(() => {
        document.getElementById("aeronaveNome").value = "";
        carregarAeronaves();
    });
}

// ================= COMPATIBILIDADE =================
function carregarCompatibilidade() {
    Promise.all([
        fetch("/admin/posicoes").then(r => r.json()),
        fetch("/admin/aeronaves").then(r => r.json())
    ]).then(([posicoes, aeronaves]) => {

        const select = document.getElementById("compPosicao");
        const div = document.getElementById("listaCheckboxAeronaves");

        select.innerHTML = "";
        div.innerHTML = "";

        posicoes.forEach(p => {
            select.innerHTML += `
                <option value="${p.id}">
                    ${p.local} - ${p.numero}
                </option>`;
        });

        aeronaves.forEach(a => {
            div.innerHTML += `
                <label>
                    <input type="checkbox" value="${a.id}">
                    ${a.nome}
                </label><br>
            `;
        });
    });
}

function salvarCompatibilidade() {
    const posicao_id = document.getElementById("compPosicao").value;
    const checks = document.querySelectorAll("#listaCheckboxAeronaves input:checked");

    checks.forEach(c => {
        fetch("/admin/compatibilidades", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({
                posicao_id,
                aeronave_id: c.value
            })
        });
    });

    alert("Compatibilidade salva");
}

function carregarVoos() {
    fetch("/admin/voos")
        .then(r => r.json())
        .then(voos => {
            const ul = document.getElementById("listaVoos");
            ul.innerHTML = "";

            voos.forEach(v => {
                ul.innerHTML += `
                    <li>
                        ${v.numero} | ${v.origem} → ${v.destino}
                        (${v.aeronave}) - ${v.status}
                    </li>
                `;
            });
        });
}

function carregarAeronavesSelect() {
    fetch("/admin/aeronaves")
        .then(r => r.json())
        .then(aeronaves => {
            const select = document.getElementById("vooAeronave");
            select.innerHTML = "";

            aeronaves.forEach(a => {
                select.innerHTML += `
                    <option value="${a.id}">
                        ${a.nome}
                    </option>
                `;
            });
        });
}

function cadastrarVoo() {
    const numero = document.getElementById("vooNumero").value;
    const origem = document.getElementById("vooOrigem").value;
    const destino = document.getElementById("vooDestino").value;
    const modelo_id = document.getElementById("vooAeronave").value;

    fetch("/admin/voos", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({
            numero,
            origem,
            destino,
            modelo_id
        })
    }).then(() => {
        document.getElementById("vooNumero").value = "";
        document.getElementById("vooOrigem").value = "";
        document.getElementById("vooDestino").value = "";

        carregarVoos();
    });
}