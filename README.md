# 🌹 Loja Lerru Paris

Loja online de perfumes com gestão de pedidos, relatórios e integração WhatsApp.

---

## 🚀 Como Abrir

### **Opção 1: Clique Duplo (Mais Fácil)**
✅ Clique 2x em **`abrir.bat`** para abrir o navegador automaticamente

### **Opção 2: Servidor Python (Recomendado para Desenvolvimento)**
1. Abra o terminal/PowerShell na pasta
2. Execute:
   ```bash
   python servidor.py
   ```
3. O navegador abrirá automaticamente em `http://localhost:8000`
4. Salve o `index.html` e recarregue o navegador (Ctrl+R)

### **Opção 3: Abrir Direto**
- Clique em `index.html` com botão direito → "Abrir com" → Navegador

---

## 📋 Funções Implementadas

### 👤 Cliente (Sem Login)
- **Aba "Fazer Pedido"**: Browse de produtos com filtros
- **Carrinho**: Adicionar itens, ajustar quantidade, ver total
- **Pagamento**: Pix com 5% de desconto ou 30 dias após o recebimento
- **Pix**: Exibe o valor com desconto e a chave Pix para copiar
- **Confirmar**: Salva o pedido e abre o WhatsApp para Richard
- Entrega prevista em 3 dias para pedidos feitos pelo cliente

### 👨‍💼 Admin (Login: `1234`)
- **Aba "Pedido"**: Ver pedidos do admin, gerenciar carrinho
- **Aba "Financeiro"**: Resumos, filtros, vendas, custos, lucros e ações de status
- **Ações**: Avisar Gil, separar, marcar pago e reabrir pedidos
- **Aba "Relatórios"**:
  - Filtrar por data
  - Ver: vendas, custos, lucros, status dos pedidos
  - Exportar para Excel (`.xlsx`) ou CSV quando a biblioteca estiver indisponível

### 📦 Gil (Login: `gil1234`)
- Painel exclusivo de separação e entrega
- Lista de pedidos abertos/pendentes e separados
- Ações para marcar como separado ou entregue
- Não exibe preços, custos, lucro ou valores financeiros
- Pode enviar o relatório de itens do dia para o próprio WhatsApp

---

## 🛠️ Dados Salvos Automaticamente

Todos os pedidos são salvos no **localStorage** do navegador:
- Chave: `lerru_pedidos`
- Dados persistem ao recarregar a página
- Nunca se perdem (enquanto não limpar cache)

---

## 📱 WhatsApp Integration

**Richard** (Dono):
- Número: 55 19 9741-2456 (5)
- Recebe pedidos dos dois checkouts
- A mensagem contém itens, valores, lucro e condições de pagamento

**Gil** (Fornecedor):
- Número: 55 19 9918-4489 (2)
- Recebe avisos de pedidos para separar
- Recebe o relatório diário com produtos, tamanhos e quantidades agrupadas

---

## 🎨 Visual

- **Paleta**: Escuro (#16151f) + Dourado (#b8860b)
- **Produtos**: 24 femininos, 22 masculinos, 5 cuidados
- **Responsive**: Funciona em mobile e desktop

---

## 💾 Dados de Teste

### Perfumes (Exemplo)
- **15ml**: R$40 (compra: R$22,50)
- **50ml**: R$100 (compra: R$75,00)
- **Body Splash**: R$40 (compra: R$26,00)
- **Creme**: R$30 (compra: R$22,50)
- **Aromatizador**: R$26 (compra: R$16,00)

### Senhas
- **Richard** (Admin): `1234`
- **Gil** (Fornecedor/Separação): `gil1234`

---

## 🐛 Troubleshooting

### "Erro ao abrir servidor.py"
- Certifique-se que Python 3+ está instalado
- Execute no PowerShell: `python --version`

### "Página em branco"
- Recarregue: **Ctrl+R** ou **F5**
- Limpe cache: **Ctrl+Shift+Delete**

### "Dados sumiram"
- Dados estão no localStorage
- Nunca feche o navegador durante operações críticas

### "WhatsApp não abre"
- Certifique-se de ter WhatsApp instalado ou acesso a wa.me
- Número deve ter código do país (+55)

---

## 📂 Arquivos

```
loja-lerru/
├── index.html          ← Arquivo principal (abra este!)
├── abrir.bat          ← Atalho para abrir no navegador
├── servidor.py        ← Servidor local com hot-reload
└── README.md          ← Este arquivo
```

---

## 📝 Notas

- Tudo funciona com **JavaScript puro** (sem dependências)
- Tailwind CSS carregado via CDN
- Compatível com Chrome, Firefox, Edge, Safari

---

**Versão**: 1.0  
**Última atualização**: Dezembro 2026  
**Status**: ✅ Produção
