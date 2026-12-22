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
- **Confirmar**: Salva o pedido e abre o WhatsApp para Richard na mesma aba; o cliente deve confirmar o envio.
- A mensagem do pedido inclui o endereço da loja. Se o endereço for `127.0.0.1` ou `localhost`, ele é local e não abre em outro aparelho; para um link público que funcione no celular e no computador, é necessário publicar a loja em uma hospedagem.
- Em aparelhos diferentes, o armazenamento local não é compartilhado. No endereço publicado, Richard deve abrir o link do pedido recebido pelo WhatsApp e entrar no painel para importá-lo. Esse link contém dados do cliente e deve ser tratado como confidencial.
- Entrega prevista em 3 dias para pedidos feitos pelo cliente

### 👨‍💼 Admin (Login: `1234`)
- **Aba "Pedido"**: Ver pedidos do admin, gerenciar carrinho
- **Relatório do dia em Pedidos**: Filtre por data e status. "Todos" inclui os pedidos da data em qualquer status, exceto cancelados. O resumo financeiro separa cada item por forma de pagamento, na tela e na mensagem ao Richard; a mensagem ao Gil contém apenas itens e quantidades. O envio precisa ser confirmado no WhatsApp.
- Os novos pedidos registram a data do pedido. Pedidos sem essa data não aparecem ao consultar por data do pedido; para consultá-los, é possível usar a data prevista de entrega.
- No painel, pedidos com o custo antigo de aromatizador identificado são corrigidos para R$ 16 por unidade quando os totais conferem; o custo total e o lucro são recalculados, sem alterar a venda. Pedidos com dados inconsistentes são sinalizados para conferência.
- **Aba "Financeiro"**: Resumos, filtros, vendas, custos, lucros e ações de status
- **Zerar histórico** no Financeiro exige a senha de Richard e confirmação. Antes de limpar os pedidos e a chave local do carrinho, salva um backup no navegador e tenta baixar um arquivo `.txt`; mantenha o arquivo em local seguro. A operação afeta somente o navegador e endereço atuais: a cópia do servidor não é apagada, e os identificadores arquivados impedem a reimportação neste navegador. Carrinhos que estejam abertos em outras abas permanecem na memória até recarregá-las.
- No Financeiro, vendas e lucro estimado de hoje usam a data do pedido e incluem valores pendentes; "Recebido hoje" usa a data do pagamento confirmado.
- O relatório de pagamentos ao fornecedor lista os pedidos não cancelados ainda não pagos ao fornecedor, com itens e custo. Selecione todos ou apenas alguns pedidos e confirme o registro do pagamento; o botão não transfere dinheiro. Pedidos sem custo válido são sinalizados e não entram no total. Pedidos com identificação no servidor só são marcados após a confirmação do servidor.
- No Financeiro e em Relatórios, os botões de envio preparam os pedidos feitos hoje, exceto cancelados: itens e quantidades para o Gil, ou relatório com valores para Richard. Cada mensagem precisa ser confirmada no WhatsApp.
- **Ações**: Avisar Gil, separar, marcar pago e reabrir pedidos
- Ao confirmar um pedido, o painel tenta abrir a mensagem do Gil sem valores e destaca os links individuais para Gil e cliente. Envie uma mensagem por vez e volte ao painel; é necessário confirmar cada envio no WhatsApp. O navegador não envia nem confirma essas mensagens automaticamente.
- **Aba "Relatórios"**:
  - Mostra uma tabela de preços de referência do painel com custo, venda e lucro por unidade sem desconto. Pix, kits e preços registrados em pedidos podem resultar em valores diferentes. O editor no Financeiro não altera a loja e suas alterações duram até recarregar a página.
  - Usa a data do pedido por padrão; também permite consultar por pagamento, entrega ou vencimento.
  - Filtrar por intervalo aberto ou fechado, por datas específicas ou por todo o período. Para datas avulsas, adicione cada uma e clique em "Aplicar filtro"; para remover o limite, use "Todo o período". Pedidos sem a data escolhida não entram na consulta.
  - Passe o mouse sobre filtros e botões para consultar as explicações.
  - Ver: vendas, custos, lucros, status dos pedidos
  - O tamanho no ranking de produtos mostra o volume do frasco e, nos kits, os componentes e volumes identificáveis; informações insuficientes aparecem como `—`.
  - Exportar para Excel (`.xlsx`) ou CSV quando a biblioteca estiver indisponível
- **Aba "Promoções"**: Richard e Gil podem reunir os contatos dos pedidos com os contatos manuais salvos em `lerru_contatos`, selecionar destinatários e preparar mensagens. `LINK_LOJA` no início de `admin.html` define o endereço usado nas campanhas; confirme que ele está publicado antes de divulgar. O navegador pode bloquear janelas: use os links individuais disponíveis e confirme cada envio no WhatsApp.
  - Para cadastrar vários contatos, use **Selecionar contatos da agenda** em um navegador compatível ou exporte a agenda do celular como arquivo `.vcf` e use **Importar contatos**. O WhatsApp não disponibiliza sua lista diretamente ao site. Os números brasileiros com DDD são deduplicados, processados localmente e salvos neste navegador; a importação não envia mensagens nem confirma se o número tem WhatsApp.

### 📦 Gil (Login: `gil1234`)
- Painel de separação e entrega e aba de promoções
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
- **Body Splash 200ml**: R$40 (compra: R$26,00)
- **Creme 200ml**: R$40 (compra: R$22,50)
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
