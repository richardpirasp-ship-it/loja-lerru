#!/usr/bin/env node

const fs = require('fs');
const path = require('path');

// Extrair catálogo do arquivo index.html
const indexPath = path.join(__dirname, 'index.html');
const content = fs.readFileSync(indexPath, 'utf-8');

// Expresão regular para extrair o catálogo
const catalogMatch = content.match(/const CATALOGO = \[([\s\S]*?)\];/);
if (!catalogMatch) {
  console.error('❌ Não foi possível encontrar o CATALOGO no index.html');
  process.exit(1);
}

// Parse do catálogo
const catalogStr = '[' + catalogMatch[1] + ']';
let catalogo;
try {
  catalogo = eval(catalogStr);
} catch (e) {
  console.error('❌ Erro ao fazer parse do catálogo:', e.message);
  process.exit(1);
}

// Organizar por categoria
const porCategoria = {};
catalogo.forEach(produto => {
  if (!porCategoria[produto.cat]) {
    porCategoria[produto.cat] = [];
  }
  porCategoria[produto.cat].push(produto);
});

// Gerar HTML do índice
const htmlIndice = `<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Índice de Produtos - Lerru Paris Parfum's</title>
  <style>
    * { box-sizing: border-box; }
    body {
      font-family: system-ui, -apple-system, 'Segoe UI', sans-serif;
      line-height: 1.6;
      color: #333;
      background: #f5f5f5;
      margin: 0;
      padding: 20px;
    }
    .container {
      max-width: 1000px;
      margin: 0 auto;
      background: white;
      padding: 30px;
      border-radius: 8px;
      box-shadow: 0 2px 8px rgba(0,0,0,0.1);
    }
    h1 {
      text-align: center;
      color: #211c20;
      margin-bottom: 10px;
      font-family: Georgia, serif;
    }
    .subtitle {
      text-align: center;
      color: #766b71;
      margin-bottom: 30px;
      font-size: 14px;
    }
    h2 {
      color: #ad777e;
      border-bottom: 2px solid #ad777e;
      padding-bottom: 10px;
      margin-top: 30px;
      margin-bottom: 20px;
    }
    .produtos-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
      gap: 15px;
      margin-bottom: 30px;
    }
    .produto-item {
      border: 1px solid #eee;
      padding: 15px;
      border-radius: 6px;
      background: #fafafa;
      transition: all 0.2s;
    }
    .produto-item:hover {
      background: white;
      border-color: #ad777e;
      box-shadow: 0 2px 6px rgba(173, 119, 126, 0.1);
    }
    .produto-nome {
      font-weight: bold;
      color: #211c20;
      margin-bottom: 5px;
      font-size: 15px;
    }
    .produto-insp {
      color: #766b71;
      font-size: 12px;
      margin-bottom: 8px;
      font-style: italic;
    }
    .produto-comp {
      color: #666;
      font-size: 12px;
      line-height: 1.4;
    }
    .stats {
      background: #f0e8ea;
      padding: 20px;
      border-radius: 6px;
      margin-top: 20px;
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
      gap: 15px;
      text-align: center;
    }
    .stat {
      padding: 10px;
    }
    .stat-valor {
      font-size: 24px;
      font-weight: bold;
      color: #ad777e;
    }
    .stat-label {
      font-size: 12px;
      color: #766b71;
      text-transform: uppercase;
      margin-top: 5px;
    }
    .back-link {
      display: inline-block;
      margin-bottom: 20px;
      color: #ad777e;
      text-decoration: none;
      font-size: 14px;
    }
    .back-link:hover {
      text-decoration: underline;
    }
  </style>
</head>
<body>
  <div class="container">
    <a href="index.html" class="back-link">← Voltar para loja</a>
    <h1>✦ Índice de Produtos</h1>
    <p class="subtitle">Lerru Paris - Catálogo Completo de Perfumes</p>
    
    <div class="stats">
      <div class="stat">
        <div class="stat-valor">${catalogo.length}</div>
        <div class="stat-label">Total de Produtos</div>
      </div>
      <div class="stat">
        <div class="stat-valor">${Object.keys(porCategoria).length}</div>
        <div class="stat-label">Categorias</div>
      </div>
      <div class="stat">
        <div class="stat-valor">${porCategoria.feminino ? porCategoria.feminino.length : 0}</div>
        <div class="stat-label">Feminino</div>
      </div>
      <div class="stat">
        <div class="stat-valor">${porCategoria.masculino ? porCategoria.masculino.length : 0}</div>
        <div class="stat-label">Masculino</div>
      </div>
    </div>

${Object.entries(porCategoria).map(([categoria, produtos]) => `
    <h2>${categoria.charAt(0).toUpperCase() + categoria.slice(1)}</h2>
    <div class="produtos-grid">
${produtos.map(p => `
      <div class="produto-item">
        <div class="produto-nome">${p.nome}</div>
        <div class="produto-insp">Inspirado em: ${p.insp}</div>
        <div class="produto-comp">Composição: ${p.comp}</div>
      </div>
`).join('')}
    </div>
`).join('')}

  </div>
</body>
</html>`;

// Salvar arquivo
const outputPath = path.join(__dirname, 'indice.html');
fs.writeFileSync(outputPath, htmlIndice, 'utf-8');

// Gerar JSON também
const jsonPath = path.join(__dirname, 'catalogo.json');
fs.writeFileSync(jsonPath, JSON.stringify({ catalogo, porCategoria }, null, 2), 'utf-8');

console.log('✅ Índices gerados com sucesso!');
console.log(`📄 indice.html - ${(fs.statSync(outputPath).size / 1024).toFixed(2)} KB`);
console.log(`📋 catalogo.json - ${(fs.statSync(jsonPath).size / 1024).toFixed(2)} KB`);
console.log('\n📊 Resumo:');
console.log(`   Total: ${catalogo.length} produtos`);
Object.entries(porCategoria).forEach(([cat, prods]) => {
  console.log(`   ${cat}: ${prods.length} produtos`);
});
