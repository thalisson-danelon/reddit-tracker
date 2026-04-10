import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import { exec } from 'child_process'
import fs from 'fs'

// Plugin para forçar atualizar o navegador do usuário
function watchJsonReload() {
  return {
    name: 'watch-json-reload',
    enforce: 'post',
    handleHotUpdate({ file, server }) {
      if (file.endsWith('data.json')) {
        console.log('🔄 data.json atualizado! Forçando reload no client...');
        server.ws.send({
          type: 'full-reload',
          path: '*'
        });
      }
    },
  }
}

// https://vite.dev/config/
export default defineConfig({
  plugins: [
    react(),
    watchJsonReload(),
    {
      name: 'automation-api',
      configureServer(server) {
        // Criando uma pseudo-API rápida dentro do Vite Dev Server 
        // para comunicar o Frontend React com o Python no Backend local.
        server.middlewares.use('/api/refresh', (req, res) => {
          res.setHeader('Content-Type', 'application/json');
          
          // Executamos o script python de automação rodando do diretório raiz ('..')
          exec('python execution/fetch_reddit_posts.py', { cwd: '..' }, (err, stdout, stderr) => {
            if (err) {
              console.error('Erro na automação:', err);
              res.statusCode = 500;
              res.end(JSON.stringify({error: err.message}));
              return;
            }
            
            try {
               // Copiando o novo JSON para a pasta pública do React para poder ser listado
               fs.copyFileSync('../.tmp/reddit_top_posts.json', './public/data.json');
               res.statusCode = 200;
               res.end(JSON.stringify({success: true}));
            } catch(e) {
               console.error('Erro ao mover arquivo:', e);
               res.statusCode = 500;
               res.end(JSON.stringify({error: e.message}));
            }
          });
        });
      }
    }
  ],
})
