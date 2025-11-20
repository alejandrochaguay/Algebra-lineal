const fs = require('fs');
const path = require('path');
const { createExtractorFromFile } = require('node-unrar-js');

async function extractRAR() {
  const rarPath = '/vercel/sandbox/uploads/CalculadoraFisica.rar';
  const outputDir = '/vercel/sandbox/extracted';
  
  if (!fs.existsSync(outputDir)) {
    fs.mkdirSync(outputDir, { recursive: true });
  }
  
  try {
    const extractor = await createExtractorFromFile({
      filepath: rarPath,
      targetPath: outputDir
    });
    
    const extracted = extractor.extract();
    const files = [...extracted.files];
    
    console.log('Archivos extraídos:');
    files.forEach(file => {
      console.log(`- ${file.fileHeader.name}`);
    });
    
    console.log(`\nTotal: ${files.length} archivos extraídos en ${outputDir}`);
  } catch (error) {
    console.error('Error al extraer:', error.message);
  }
}

extractRAR();
