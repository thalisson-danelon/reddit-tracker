import logging
import os

def get_logger(name):
    """
    Retorna uma instância de logger compartilhada.
    Todos os logs serão gravados em um arquivo central 'automation.log' na raiz do projeto,
    além de serem exibidos no terminal (console).
    """
    logger = logging.getLogger(name)
    
    # Evita adicionar múltiplos handlers caso o logger já tenha sido configurado
    if not logger.handlers:
        logger.setLevel(logging.INFO)
        
        # Caminho absoluto para o arquivo de log na raiz do projeto
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        log_file = os.path.join(base_dir, 'automation.log')
        
        # Handler para escrever no arquivo
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(logging.INFO)
        
        # Handler para printar no terminal simultaneamente
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        
        # Formato limpo e consistente para debug
        formatter = logging.Formatter('%(asctime)s - [%(levelname)s] - %(name)s: %(message)s', datefmt='%Y-%m-%d %H:%M:%S')
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        logger.addHandler(file_handler)
        logger.addHandler(console_handler)
        
    return logger
