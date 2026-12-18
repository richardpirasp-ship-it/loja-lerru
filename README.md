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
- **Confirmar**: Envia pedido + abre WhatsApp para Richard automaticamente

### 👨‍💼 Admin (Login: `1234`)
- **Aba "Pedido"**: Ver pedidos do admin, gerenciar carrinho
- **Aba "Financeiro"**: Controle de pedidos, editar preços, contas a pagar
- **Aba "Relatórios"** (Login: `1234` ou `gil1234`):
  - Filtrar por data
  - Ver: vendas, custos, lucros, status dos pedidos
  - Exportar para Excel (CSV)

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
- Recebe notificação ao cliente confirmar pedido
- Contém: nome, WhatsApp, itens, total e status

**Gil** (Fornecedor):
- Número: 55 19 9918-4489 (2)
- Para avisar sobre pedidos a separar/entregar
- (Em desenvolvimento)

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
- **Gil** (Fornecedor/Relatórios): `gil1234`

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
