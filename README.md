# Analisador de Gastos

Script em Python que simula uma base de gastos, trata problemas de qualidade
nos dados e gera um relatório + gráfico com pandas e matplotlib.

## O que o script faz

1. **Gera os dados** — cria uma base fictícia com ~33 registros de gastos
   (data, categoria, valor, status), incluindo de propósito alguns problemas
   comuns: um valor nulo, categorias escritas de formas diferentes
   (`"Aluguel "`, `"FORNECEDOR"`), uma data em formato diferente das outras
   e uma linha duplicada.
2. **Explora os dados sujos** — mostra os tipos de coluna, quantidade de
   nulos e os valores únicos de categoria, pra evidenciar os problemas antes
   de mexer em qualquer coisa.
3. **Limpa os dados**:
   - Categoria: `strip()` + `lower()` pra padronizar.
   - Data: conversão para `datetime`, com fallback pra formato `dd/mm/aaaa`.
   - Valor nulo: preenchido com a **mediana da própria categoria** (decidi
     não remover a linha porque a base já é pequena, e preencher mantém as
     outras informações do registro, como status e data).
   - Remove linhas duplicadas.
4. **Analisa** — total por categoria, total por mês, top 3 maiores gastos e
   contagem de registros pagos vs. pendentes.
5. **Imprime um relatório** organizado no terminal.
6. **Gera um gráfico** (`grafico.png`) com o total gasto por categoria.

## Como rodar

```bash
pip install pandas matplotlib
python analisador.py
```

Isso imprime o relatório completo no terminal e gera o arquivo `grafico.png`
na mesma pasta.

## Estrutura

```
analisador.py   -> script único com todo o processo
grafico.png     -> gerado ao rodar o script
README.md       -> este arquivo
```
