/* Dados 100% fictícios da demonstração. Gerado a partir de data/*.csv.
   Nas etiquetas, as datas são deslocamentos em dias a partir de "hoje",
   para o painel sempre ter o que mostrar, em qualquer dia que a demo for aberta. */
window.DEMO = {
  restaurante: "Bistrô Exemplo",
  lojas: ["Unidade Centro", "Unidade Jardins"],
  responsaveis: ["Turno manhã", "Turno tarde", "Praça quente", "Confeitaria", "Massas"],
  itens: [
    {
      "id": "101",
      "nome": "Frango desfiado cozido",
      "categoria": "Proteínas",
      "unidade": "Pote",
      "alergenos": [],
      "modos": [
        {
          "modo": "Refrigerado",
          "dias": 3,
          "temp": "Máx 5°C"
        },
        {
          "modo": "Congelado",
          "dias": 30,
          "temp": "-18°C"
        },
        {
          "modo": "Descongelado",
          "dias": 2,
          "temp": "Máx 5°C"
        }
      ]
    },
    {
      "id": "102",
      "nome": "Molho branco",
      "categoria": "Molhos",
      "unidade": "Pote",
      "alergenos": [
        "Leite",
        "Trigo"
      ],
      "modos": [
        {
          "modo": "Refrigerado",
          "dias": 3,
          "temp": "Máx 5°C"
        },
        {
          "modo": "Congelado",
          "dias": 30,
          "temp": "-18°C"
        },
        {
          "modo": "Descongelado",
          "dias": 1,
          "temp": "Máx 5°C"
        }
      ]
    },
    {
      "id": "103",
      "nome": "Arroz cozido",
      "categoria": "Guarnições",
      "unidade": "Cuba",
      "alergenos": [],
      "modos": [
        {
          "modo": "Refrigerado",
          "dias": 3,
          "temp": "Máx 5°C"
        }
      ]
    },
    {
      "id": "104",
      "nome": "Caldo de legumes",
      "categoria": "Bases",
      "unidade": "Balde",
      "alergenos": [],
      "modos": [
        {
          "modo": "Refrigerado",
          "dias": 4,
          "temp": "Máx 5°C"
        },
        {
          "modo": "Congelado",
          "dias": 60,
          "temp": "-18°C"
        },
        {
          "modo": "Descongelado",
          "dias": 2,
          "temp": "Máx 5°C"
        }
      ]
    },
    {
      "id": "105",
      "nome": "Feijão cozido",
      "categoria": "Guarnições",
      "unidade": "Pote",
      "alergenos": [],
      "modos": [
        {
          "modo": "Refrigerado",
          "dias": 3,
          "temp": "Máx 5°C"
        },
        {
          "modo": "Congelado",
          "dias": 30,
          "temp": "-18°C"
        },
        {
          "modo": "Descongelado",
          "dias": 2,
          "temp": "Máx 5°C"
        }
      ]
    },
    {
      "id": "106",
      "nome": "Massa fresca de ovos",
      "categoria": "Massas",
      "unidade": "Pacote",
      "alergenos": [
        "Ovo",
        "Trigo"
      ],
      "modos": [
        {
          "modo": "Refrigerado",
          "dias": 2,
          "temp": "Máx 5°C"
        },
        {
          "modo": "Congelado",
          "dias": 30,
          "temp": "-18°C"
        },
        {
          "modo": "Descongelado",
          "dias": 1,
          "temp": "Máx 5°C"
        }
      ]
    },
    {
      "id": "107",
      "nome": "Açúcar refinado (aberto)",
      "categoria": "Secos",
      "unidade": "Pote",
      "alergenos": [],
      "modos": [
        {
          "modo": "Ambiente",
          "dias": 90,
          "temp": "Local seco"
        }
      ]
    },
    {
      "id": "108",
      "nome": "Creme de leite fresco (aberto)",
      "categoria": "Laticínios",
      "unidade": "Pote",
      "alergenos": [
        "Leite"
      ],
      "modos": [
        {
          "modo": "Refrigerado",
          "dias": 3,
          "temp": "Máx 5°C"
        }
      ]
    },
    {
      "id": "109",
      "nome": "Vinagrete",
      "categoria": "Molhos",
      "unidade": "Pote",
      "alergenos": [],
      "modos": [
        {
          "modo": "Refrigerado",
          "dias": 2,
          "temp": "Máx 5°C"
        }
      ]
    },
    {
      "id": "110",
      "nome": "Molho de tomate artesanal com manjericão e alho assado",
      "categoria": "Molhos",
      "unidade": "Balde",
      "alergenos": [],
      "modos": [
        {
          "modo": "Refrigerado",
          "dias": 4,
          "temp": "Máx 5°C"
        },
        {
          "modo": "Congelado",
          "dias": 60,
          "temp": "-18°C"
        },
        {
          "modo": "Descongelado",
          "dias": 2,
          "temp": "Máx 5°C"
        }
      ]
    },
    {
      "id": "111",
      "nome": "Maionese caseira",
      "categoria": "Molhos",
      "unidade": "Pote",
      "alergenos": [
        "Ovo"
      ],
      "modos": [
        {
          "modo": "Refrigerado",
          "dias": 2,
          "temp": "Máx 4°C"
        }
      ]
    },
    {
      "id": "112",
      "nome": "Farinha de trigo (aberta)",
      "categoria": "Secos",
      "unidade": "Pote",
      "alergenos": [
        "Trigo"
      ],
      "modos": [
        {
          "modo": "Ambiente",
          "dias": 30,
          "temp": "Local seco"
        }
      ]
    },
    {
      "id": "113",
      "nome": "Queijo muçarela fatiado",
      "categoria": "Laticínios",
      "unidade": "Bandeja",
      "alergenos": [
        "Leite"
      ],
      "modos": [
        {
          "modo": "Refrigerado",
          "dias": 5,
          "temp": "Máx 5°C"
        }
      ]
    },
    {
      "id": "114",
      "nome": "Calda de chocolate",
      "categoria": "Confeitaria",
      "unidade": "Pote",
      "alergenos": [
        "Leite",
        "Soja"
      ],
      "modos": [
        {
          "modo": "Refrigerado",
          "dias": 7,
          "temp": "Máx 5°C"
        }
      ]
    },
    {
      "id": "115",
      "nome": "Carne moída refogada com cebola pimentão e cheiro-verde da horta",
      "categoria": "Proteínas",
      "unidade": "Pote",
      "alergenos": [],
      "modos": [
        {
          "modo": "Refrigerado",
          "dias": 2,
          "temp": "Máx 5°C"
        },
        {
          "modo": "Congelado",
          "dias": 30,
          "temp": "-18°C"
        },
        {
          "modo": "Descongelado",
          "dias": 1,
          "temp": "Máx 5°C"
        }
      ]
    }
  ],
  etiquetas: [
    {
      "id": "E001",
      "itemId": "109",
      "loja": "Unidade Centro",
      "modo": "Refrigerado",
      "manipulacao": -3,
      "descongelamento": null,
      "resp": "Turno manhã",
      "baixa": null
    },
    {
      "id": "E002",
      "itemId": "111",
      "loja": "Unidade Centro",
      "modo": "Refrigerado",
      "manipulacao": -2,
      "descongelamento": null,
      "resp": "Turno manhã",
      "baixa": null
    },
    {
      "id": "E003",
      "itemId": "103",
      "loja": "Unidade Centro",
      "modo": "Refrigerado",
      "manipulacao": -3,
      "descongelamento": null,
      "resp": "Turno tarde",
      "baixa": null
    },
    {
      "id": "E004",
      "itemId": "102",
      "loja": "Unidade Centro",
      "modo": "Descongelado",
      "manipulacao": -18,
      "descongelamento": -1,
      "resp": "Praça quente",
      "baixa": null
    },
    {
      "id": "E005",
      "itemId": "101",
      "loja": "Unidade Centro",
      "modo": "Refrigerado",
      "manipulacao": -1,
      "descongelamento": null,
      "resp": "Praça quente",
      "baixa": null
    },
    {
      "id": "E006",
      "itemId": "113",
      "loja": "Unidade Centro",
      "modo": "Refrigerado",
      "manipulacao": -2,
      "descongelamento": null,
      "resp": "Turno manhã",
      "baixa": null
    },
    {
      "id": "E007",
      "itemId": "114",
      "loja": "Unidade Centro",
      "modo": "Refrigerado",
      "manipulacao": -5,
      "descongelamento": null,
      "resp": "Confeitaria",
      "baixa": null
    },
    {
      "id": "E008",
      "itemId": "104",
      "loja": "Unidade Centro",
      "modo": "Congelado",
      "manipulacao": -9,
      "descongelamento": null,
      "resp": "Turno tarde",
      "baixa": null
    },
    {
      "id": "E009",
      "itemId": "106",
      "loja": "Unidade Centro",
      "modo": "Refrigerado",
      "manipulacao": -3,
      "descongelamento": null,
      "resp": "Massas",
      "baixa": {
        "motivo": "usado",
        "em": -1
      }
    },
    {
      "id": "E010",
      "itemId": "101",
      "loja": "Unidade Centro",
      "modo": "Descongelado",
      "manipulacao": -30,
      "descongelamento": -1,
      "resp": "Praça quente",
      "baixa": null
    },
    {
      "id": "E011",
      "itemId": "105",
      "loja": "Unidade Jardins",
      "modo": "Refrigerado",
      "manipulacao": -4,
      "descongelamento": null,
      "resp": "Turno manhã",
      "baixa": null
    },
    {
      "id": "E012",
      "itemId": "108",
      "loja": "Unidade Jardins",
      "modo": "Refrigerado",
      "manipulacao": -2,
      "descongelamento": null,
      "resp": "Confeitaria",
      "baixa": null
    },
    {
      "id": "E013",
      "itemId": "110",
      "loja": "Unidade Jardins",
      "modo": "Refrigerado",
      "manipulacao": -1,
      "descongelamento": null,
      "resp": "Turno tarde",
      "baixa": null
    },
    {
      "id": "E014",
      "itemId": "112",
      "loja": "Unidade Jardins",
      "modo": "Ambiente",
      "manipulacao": -28,
      "descongelamento": null,
      "resp": "Turno manhã",
      "baixa": null
    },
    {
      "id": "E015",
      "itemId": "111",
      "loja": "Unidade Jardins",
      "modo": "Refrigerado",
      "manipulacao": -4,
      "descongelamento": null,
      "resp": "Turno manhã",
      "baixa": {
        "motivo": "perda",
        "em": -2
      }
    }
  ]
};
