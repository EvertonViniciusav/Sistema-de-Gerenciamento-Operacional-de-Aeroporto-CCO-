let posicaoSelecionada = null;

function abrirModal(el) {
    posicaoSelecionada = el;

    document.getElementById("modalLocal").innerText = el.dataset.local;
    document.getElementById("modalNumero").innerText = el.dataset.numero;
    document.getElementById("modalStatus").innerText = el.dataset.status;

    // CONTROLE DE ÁREAS
    document.getElementById("areaAlocacao").style.display =
        el.dataset.status === "livre" ? "block" : "none";

    document.getElementById("areaDesalocar").style.display =
        el.dataset.status === "ocupada" ? "block" : "none";

    if (el.dataset.status === "livre") {
        carregarVoos();
    }

    document.getElementById("modal").style.display = "block";
}

function fecharModal() {
    document.getElementById("modal").style.display = "none";
    posicaoSelecionada = null;
}

function carregarVoos() {
    fetch("/admin/voos/aguardando")
        .then(r => r.json())
        .then(voos => {
            const select = document.getElementById("selectVoo");
            select.innerHTML = "";

            voos.forEach(v => {
                const opt = document.createElement("option");
                opt.value = v.id;
                opt.textContent = v.numero;
                select.appendChild(opt);
            });
        });
}

function alocarVoo() {
    const vooId = document.getElementById("selectVoo").value;

    fetch("/admin/alocar", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            voo_id: vooId,
            numero: posicaoSelecionada.dataset.numero,
            local: posicaoSelecionada.dataset.local
        })
    })
    .then(r => r.json())
    .then(res => {
        if (res.sucesso) location.reload();
        else alert(res.erro);
    });
}

function desalocar() {
    if (!confirm("Desalocar este voo?")) return;

    fetch(`/admin/desalocar/${posicaoSelecionada.dataset.id}`, {
        method: "POST"
    }).then(() => location.reload());
}

function bloquear() {
    if (posicaoSelecionada.dataset.status === "ocupada") {
        alert("Desaloque o voo antes de bloquear a posição.");
        return;
    }
    atualizarStatus("bloqueada");
}

function liberar() {
    if (posicaoSelecionada.dataset.status === "ocupada") {
        if (confirm("Deseja realmente desalocar este voo?")) {
            fetch(`/admin/desalocar/${posicaoSelecionada.dataset.id}`, {
                method: "POST"
            }).then(() => location.reload());
        }
    } else {
        atualizarStatus("livre");
    }
}


function atualizarStatus(status) {
    fetch("/admin/posicao/status", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            numero: posicaoSelecionada.dataset.numero,
            local: posicaoSelecionada.dataset.local,
            status: status
        })
    }).then(() => location.reload());
}

window.onclick = function(e) {
    if (e.target === document.getElementById("modal")) fecharModal();
};
