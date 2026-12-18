# Changelog

## 1.0.0

### Alterado

- Código reorganizado no pacote `src/lentes/` (`comum/`, `analises/`, `framework/`), instalável com `pip install -e .`.
- Linha de comando única: `python -m lentes <comando>` ou `lentes <comando>`.
- Entradas do framework movidas para `data/entradas/`; `tabelas_payload.json` movido para `resultados/framework/`.

### Corrigido

- Margem percentual do top 10 da análise descritiva.
- Faturamento impresso na análise de atributos, que mostrava unidades.
- Período fixo no texto das regras de associação.
- Ordem instável das colunas no heatmap `08_heatmap_tipo_material.png`.
- Painel 04 e 05: eixo com o nome completo da família (antes, só a primeira letra) e sem rótulos sobrepostos.
- Painel 04 e 05: rodapé soma todos os produtos citados (a perda das 55 famílias com margem negativa é R$ 12.549, e não R$ 5.470).
- Erros de digitação nas figuras do painel; `09_ranking_ganhores_perdedores.png` renomeada para `09_ranking_ganhadores_perdedores.png`.
- Testes automatizados em `tests/`.
