function mostrarLogin() {
  document.querySelector("#spending-app").hidden = true;
  login.hidden = false;
  showLoginMessage("Sessão expirada. Faça login novamente.");
}

async function apiFetch(url, options) {
  const resposta = await fetch(url, options);

  if (resposta.status === 401) {
    mostrarLogin();
  }

  return resposta;
}

function showMessage(message) {
  const feedback = document.querySelector("#form-message");
  feedback.textContent = message;

}
function showLoginMessage(message) {
  const feedback = document.querySelector("#login-message");
  feedback.textContent = message;
}

async function carregarGastos() {
  let url = "/spendings";

  const categoria = document.querySelector("#filtro-category").value
  const de = document.querySelector("#start-date").value
  const ate = document.querySelector("#end-date").value

  const params = new URLSearchParams();
  if (categoria) params.set("category", categoria);
  if (de) params.set("start_date", de);
  if (ate) params.set("end_date", ate);

  const query = params.toString();
  url = query ? `/spendings?${query}` : "/spendings";

  const resposta = await apiFetch(url);
  if (!resposta.ok) return;
  const gastos = await resposta.json();

  const lista = document.querySelector("#spendings-list");

  lista.textContent = ""

  for (const gasto of gastos) {
    const item = document.createElement("li");
    const botao = document.createElement("button");
    const edit = document.createElement("button");
    const detalhes = document.createElement("div");
    const acoes = document.createElement("div");

    detalhes.className = "spending-details";
    acoes.className = "spending-actions";

    botao.textContent = "Excluir"
    botao.addEventListener("click", async function deletar() {
      const apagar = await apiFetch(`/spendings/${gasto.spending_id}`, {
        method: "DELETE",
      });
      if (apagar.ok) {
        await carregarGastos()
        await totalMensal()
      }
    })

    edit.textContent = "Editar"
    edit.addEventListener("click", async function editar() {
      const descricao = prompt("Nova descriçao:", gasto.description);
      const categoria = prompt("Nova categoria:", gasto.category);
      const valor = prompt("Novo valor:", gasto.value);

      const edicao = {
        "description": descricao,
        "category": categoria,
        "value": valor
      };

      const att = await apiFetch(`/spendings/${gasto.spending_id}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(edicao)
      });

      if (att.ok) {
        await carregarGastos()
        await totalMensal()
      }

      console.log(att.status);
    })

    const titulo = document.createElement("h3");
    const valor = document.createElement("strong");
    const cabecalho = document.createElement("div");
    const metadados = document.createElement("div");
    const categoriaGasto = document.createElement("span");
    const dataGasto = document.createElement("span");

    cabecalho.className = "spending-heading";
    metadados.className = "spending-meta";
    titulo.className = "spending-title";
    valor.className = "spending-amount";
    categoriaGasto.className = "spending-category";
    dataGasto.className = "spending-date";

    titulo.textContent = gasto.description || "Gasto sem descrição";
    valor.textContent = new Intl.NumberFormat("pt-BR", {
      style: "currency",
      currency: "BRL"
    }).format(Number(gasto.value));
    categoriaGasto.textContent = gasto.category;

    const dataFormatada = new Date(gasto.date).toLocaleString("pt-BR", {
      dateStyle: "short",
      timeStyle: "short"
    });

    dataGasto.textContent = dataFormatada;

    cabecalho.appendChild(titulo);
    cabecalho.appendChild(valor);
    metadados.appendChild(categoriaGasto);
    metadados.appendChild(dataGasto);
    detalhes.appendChild(cabecalho);
    detalhes.appendChild(metadados);

    acoes.appendChild(edit);
    acoes.appendChild(botao);
    item.appendChild(detalhes);
    item.appendChild(acoes);
    lista.appendChild(item);
  }
}


const categoria = document.querySelector("#filtro-category");
categoria.addEventListener("input", function filtrar() {
  carregarGastos();
});

const de = document.querySelector("#start-date");
de.addEventListener("input", function filtrar() {
  carregarGastos();
});

const ate = document.querySelector("#end-date");
ate.addEventListener("input", function filtrar() {
  carregarGastos();
});

const formulario = document.querySelector("#spending-form");

formulario.addEventListener("submit", async function (cadastro) {
  cadastro.preventDefault();
  const descricao = document.querySelector("#description").value;
  const categoria = document.querySelector("#category").value;
  const valor = document.querySelector("#value").value;
  const data = document.querySelector("#date").value;

  const gasto = {
    "description": descricao,
    "category": categoria,
    "value": valor,
    "date": data
  };

  const resposta = await apiFetch("/spendings", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(gasto)
  });
  if (resposta.ok) {
    await carregarGastos();
    await totalMensal();

    formulario.reset();

    showMessage(
      "Gasto cadastrado com sucesso!"
    );
  } else {
    showMessage(
      "Falha ao tentar cadastrar Gasto"
    )
  }

  console.log(resposta.status);
});


async function totalMensal() {
  const d = new Date();
  const ano = d.getFullYear();
  const mes = d.getMonth() + 1;

  const resposta = await apiFetch(`/spendings/monthly_total?year=${ano}&month=${mes}`);
  if (!resposta.ok) return;
  const gasto_mes = await resposta.json();

  const total = document.querySelector("#monthly-total")
  total.textContent = `Total de ${mes} de ${ano} | Gasto: R$ ${gasto_mes.total}`

  console.log(gasto_mes);
}


const login = document.querySelector("#login-form");

login.addEventListener("submit", async function (cadastro) {
  cadastro.preventDefault();
  const username = document.querySelector("#username").value;
  const password = document.querySelector("#password").value;

  const usuario = {
    "username": username,
    "password": password
  };

  const resposta = await fetch("/login", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(usuario)
  });

  if (resposta.ok) {
    showLoginMessage(
      "Login feito com sucesso!"
    );

    login.hidden = true;
    document.querySelector("#spending-app").hidden = false;

    await carregarGastos()

    await totalMensal()

  } else if (resposta.status === 429) {
    const erro = await resposta.json();
    showLoginMessage(erro.detail);
  } else {
    showLoginMessage(
      "Login inválido."
    )
  }
});

const logout = document.querySelector("#logout-button");

logout.addEventListener("click", async function sair() {
    const resposta = await fetch("/logout", {
      method: "POST"
    });
    if (resposta.ok) {
      document.querySelector("#spending-app").hidden = true;
      login.hidden = false;
      showLoginMessage("");
    }
});


async function valid_session() {
  const resposta = await fetch("/session");

  if (resposta.ok) {
    login.hidden = true;
    document.querySelector("#spending-app").hidden = false;
    await carregarGastos()
    await totalMensal()
  }
}
valid_session();
