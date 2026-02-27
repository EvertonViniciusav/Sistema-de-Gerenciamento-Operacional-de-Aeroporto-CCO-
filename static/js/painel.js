async function atualizarPainel() {
    try {
        const resposta = await fetch('/painel/voos-json');
        const voos = await resposta.json();

        const tbody = document.querySelector('table.painel tbody');
        tbody.innerHTML = ""; // limpa tabela

        voos.forEach(voo => {
            const tr = document.createElement("tr");

            tr.innerHTML = `
                <td>${voo.voo}</td>
                <td>${voo.origem}</td>
                <td>${voo.destino}</td>
                <td>${voo.aeronave}</td>
                <td class="status ${voo.status}">${voo.status}</td>
                <td>${voo.local ? voo.local + " – " + voo.posicao : '<span class="aguardando">Aguardando definição</span>'}</td>
            `;

            tbody.appendChild(tr);
        });

        // Atualiza horário
        const topo = document.querySelector('.topo p');
        let agora = new Date();
        let horario = agora.toLocaleTimeString('pt-BR', { hour12: false });
        if (topo) {
            topo.innerText = `Última atualização: ${horario}`;
        }

    } catch (erro) {
        console.error("Erro ao atualizar painel:", erro);
    }
}

// Atualiza a cada 10 segundos
setInterval(atualizarPainel, 10000);
atualizarPainel();
