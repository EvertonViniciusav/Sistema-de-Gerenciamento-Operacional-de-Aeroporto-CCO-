document.addEventListener("DOMContentLoaded", function () {
    const selectVoo = document.getElementById("voo");
    const selectPosicao = document.getElementById("posicao");

    function carregarPosicoes() {
        const optionSelecionada = selectVoo.options[selectVoo.selectedIndex];
        const modeloId = optionSelecionada.dataset.modelo;

        // Estado de loading
        selectPosicao.innerHTML = "";
        const loadingOption = document.createElement("option");
        loadingOption.textContent = "Carregando posições...";
        loadingOption.disabled = true;
        loadingOption.selected = true;
        selectPosicao.appendChild(loadingOption);

        fetch(`/admin/api/posicoes/${modeloId}`)
            .then(response => response.json())
            .then(data => {
                selectPosicao.innerHTML = "";

                if (data.length === 0) {
                    const opt = document.createElement("option");
                    opt.textContent = "Nenhuma posição disponível";
                    opt.disabled = true;
                    opt.selected = true;
                    selectPosicao.appendChild(opt);
                    return;
                }

                data.forEach(p => {
                    const opt = document.createElement("option");
                    opt.value = p.id;
                    opt.textContent = `${p.local} - Posição ${p.numero}`;
                    selectPosicao.appendChild(opt);
                });
            })
            .catch(() => {
                selectPosicao.innerHTML = "";
                const opt = document.createElement("option");
                opt.textContent = "Erro ao carregar posições";
                opt.disabled = true;
                opt.selected = true;
                selectPosicao.appendChild(opt);
            });
    }

    // Carrega ao iniciar
    carregarPosicoes();

    // Recarrega ao trocar o voo
    selectVoo.addEventListener("change", carregarPosicoes);
});
