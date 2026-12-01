
import mysql.connector
from mysql.connector import Error

try:
    # CONEXAO COM MYSQL
    conexao = mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="CyberFab"
    )

    cursor = conexao.cursor()

    # CRIAR BANCO DE DADOS
    cursor.execute("DROP DATABASE IF EXISTS CyberFab")
    cursor.execute("CREATE DATABASE CyberFab")
    cursor.execute("USE CyberFab")

    print("Banco CyberFab criado!")

    # TABELA OPERADORES
    cursor.execute("""
    CREATE TABLE Operadores (
        id_operador INT PRIMARY KEY AUTO_INCREMENT,
        nome VARCHAR(100) NOT NULL,
        matricula VARCHAR(20) UNIQUE,
        telefone VARCHAR(20),
        email VARCHAR(100),
        funcao VARCHAR(50),
        data_cadastro DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # TABELA CARGAS
    cursor.execute("""
    CREATE TABLE Cargas (
        id_carga INT PRIMARY KEY AUTO_INCREMENT,
        codigo_etiqueta VARCHAR(50) UNIQUE NOT NULL,
        descricao VARCHAR(150),
        peso DECIMAL(8,2),
        status_atual VARCHAR(30) DEFAULT 'Aguardando',
        prioridade VARCHAR(20) DEFAULT 'Normal',
        data_cadastro DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # TABELA MOVIMENTACOES
    cursor.execute("""
    CREATE TABLE Movimentacoes (
        id_movimentacao INT PRIMARY KEY AUTO_INCREMENT,
        id_operador INT,
        id_carga INT,
        origem VARCHAR(50) NOT NULL,
        destino VARCHAR(50) NOT NULL,
        status_movimentacao VARCHAR(30) DEFAULT 'Pendente',
        data_hora_inicio DATETIME DEFAULT CURRENT_TIMESTAMP,
        data_hora_fim DATETIME,
        observacoes VARCHAR(200),
        FOREIGN KEY (id_operador) REFERENCES Operadores(id_operador),
        FOREIGN KEY (id_carga) REFERENCES Cargas(id_carga)
    )
    """)

    # TABELA INFORMACOES TECNICAS
    cursor.execute("""
    CREATE TABLE Informacoes_Tecnicas (
        id_informacao INT PRIMARY KEY AUTO_INCREMENT,
        modelo_empilhadeira VARCHAR(100),
        id_arduino VARCHAR(50),
        id_bluetooth VARCHAR(50),
        motores VARCHAR(100),
        servo_motor VARCHAR(100),
        ponte_h VARCHAR(50),
        tensao_operacao VARCHAR(30),
        microcontrolador VARCHAR(100),
        descricao_tecnica VARCHAR(255)
    )
    """)

    # TABELA COMPONENTES KIT
    cursor.execute("""
    CREATE TABLE Componentes_Kit (
        id_componente INT PRIMARY KEY AUTO_INCREMENT,
        nome_componente VARCHAR(100) NOT NULL,
        quantidade INT NOT NULL,
        unidade VARCHAR(20),
        especificacao VARCHAR(150),
        categoria VARCHAR(50),
        incluido_no_kit BOOLEAN DEFAULT TRUE
    )
    """)

    # TABELA FUNCIONAMENTO
    cursor.execute("""
    CREATE TABLE Funcionamento (
        id_funcionamento INT PRIMARY KEY AUTO_INCREMENT,
        id_operador INT,
        data_hora_ligamento DATETIME NOT NULL,
        data_hora_desligamento DATETIME,
        status_funcionamento VARCHAR(30) DEFAULT 'Ligada',
        observacoes VARCHAR(200),
        FOREIGN KEY (id_operador) REFERENCES Operadores(id_operador)
    )
    """)

    # TABELA LEITURAS AMBIENTAIS
    cursor.execute("""
    CREATE TABLE Leituras_Ambientais (
        id_leitura INT PRIMARY KEY AUTO_INCREMENT,
        modelo_sensor VARCHAR(30),
        temperatura DECIMAL(5,2),
        umidade DECIMAL(5,2),
        unidade_temperatura VARCHAR(10) DEFAULT 'Celsius',
        unidade_umidade VARCHAR(10) DEFAULT '%',
        data_hora_leitura DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # TABELA PROJETOS
    cursor.execute("""
    CREATE TABLE Projetos (
        id_projeto INT PRIMARY KEY AUTO_INCREMENT,
        titulo VARCHAR(100) NOT NULL,
        nome_projeto VARCHAR(100) NOT NULL,
        data_projeto DATE NOT NULL,
        versao INT NOT NULL
    )
    """)

    # TABELA MAPEAMENTO PINOS
    cursor.execute("""
    CREATE TABLE Mapeamento_Pinos (
        id_mapeamento INT PRIMARY KEY AUTO_INCREMENT,
        id_projeto INT NOT NULL,
        modulo_shield VARCHAR(100),
        subsistema VARCHAR(150),
        pino_shield VARCHAR(50),
        pino_esp32 VARCHAR(50),
        pino_fisico VARCHAR(30),
        tipo_sinal_protocolo VARCHAR(100),
        funcao_projeto TEXT,
        observacoes_requisitos TEXT,
        FOREIGN KEY (id_projeto)
        REFERENCES Projetos(id_projeto) ON DELETE CASCADE
    )
    """)

    print("Todas as tabelas foram criadas!")

    # INSERIR OPERADOR
    cursor.execute("""
    INSERT INTO Operadores
    (nome, matricula, telefone, email, funcao)
    VALUES ('Karol', '123456', NULL, NULL, 'Operadora')
    """)

    # INSERIR CARGA
    cursor.execute("""
    INSERT INTO Cargas
    (codigo_etiqueta, descricao, peso, status_atual, prioridade)
    VALUES ('0024', 'Empilhadeira', 2.50, 'Aguardando', 'Normal')
    """)

    # INSERIR MOVIMENTACAO
    cursor.execute("""
    INSERT INTO Movimentacoes
    (id_operador, id_carga, origem, destino,
    status_movimentacao, data_hora_inicio)
    VALUES (1, 1, '90', '500', 'Concluida',
    '2026-10-26 21:00:00')
    """)

    # INSERIR INFORMACOES TECNICAS
    cursor.execute("""
    INSERT INTO Informacoes_Tecnicas
    (modelo_empilhadeira, id_arduino, id_bluetooth,
    motores, servo_motor, ponte_h, tensao_operacao,
    microcontrolador, descricao_tecnica)
    VALUES (
    'Empilhadeira STEAM EP-3',
    'Arduino Nano V3',
    'HC-05/HC-06',
    '2 motores DC 6V com caixa de reducao',
    'MG90D - 360 graus',
    'L298N - 6 a 24V',
    '6V nos motores',
    'ATmega328P compativel com Nano V3',
    'Empilhadeira robotica com controle Bluetooth'
    )
    """)

    # INSERIR COMPONENTES
    componentes = [
        ('Chassi acrilico EP-3', 1, 'unidade', 'Base de 4mm e demais pecas de 3mm', 'Estrutura'),
        ('Arduino Nano V3', 1, 'unidade', 'Placa microcontroladora', 'Eletronica'),
        ('Servo motor MG90D', 1, 'unidade', 'Rotacao de 360 graus', 'Eletronica'),
        ('Motor DC', 2, 'unidades', '6V com caixa de reducao e rodas', 'Mecanica'),
        ('Ponte H L298N', 1, 'unidade', 'Controlador de motores de 6 a 24V', 'Eletronica'),
        ('Modulo Bluetooth', 1, 'unidade', 'HC-05 ou HC-06', 'Comunicacao'),
        ('Mini chave switch', 1, 'unidade', 'Chave liga e desliga', 'Eletrica'),
        ('Jumper M/F', 20, 'unidades', 'Fios macho/femea', 'Conexao'),
        ('Jumper M/M', 5, 'unidades', 'Fios macho/macho', 'Conexao'),
        ('Fio AWG 28', 1, 'metro', 'Vermelho, preto e amarelo', 'Eletrica'),
        ('Suporte de pilhas', 1, 'unidade', 'Para 4 pilhas AA ou baterias 14500', 'Alimentacao'),
        ('Abracadeiras plasticas', 3, 'unidades', '15 cm', 'Fixacao'),
        ('Varetas plasticas', 2, 'unidades', 'Brancas ou transparentes', 'Estrutura'),
        ('LEDs brancos', 2, 'unidades', '5mm - 2V e 20mA', 'Eletronica'),
        ('Resistores', 3, 'unidades', '220R, 470R e 1K Ohms - 1/4W', 'Eletronica'),
        ('Buzzer ativo', 1, 'unidade', '5V', 'Eletronica'),
        ('Rodizio roda boba', 1, 'unidade', '25mm', 'Mecanica'),
        ('Parafusos', 8, 'unidades', '2 autoatarraxantes, 2 M2,5x12mm e 4 M2,5x16mm', 'Fixacao'),
        ('Pilhas alcalinas AA', 3, 'unidades', 'Pilhas alcalinas', 'Alimentacao'),
        ('Bateria recarregavel 14500', 1, 'unidade', '3,7V', 'Alimentacao'),
        ('DHT11', 1, 'unidade', 'Sensor adicional de temperatura e umidade', 'Sensor adicional')
    ]

    cursor.executemany("""
    INSERT INTO Componentes_Kit
    (nome_componente, quantidade, unidade, especificacao, categoria)
    VALUES (%s, %s, %s, %s, %s)
    """, componentes)

    # INSERIR FUNCIONAMENTO
    cursor.execute("""
    INSERT INTO Funcionamento
    (id_operador, data_hora_ligamento, status_funcionamento)
    VALUES (1, CURRENT_TIMESTAMP, 'Ligada')
    """)

    # INSERIR LEITURAS AMBIENTAIS
    cursor.execute("""
    INSERT INTO Leituras_Ambientais
    (modelo_sensor, temperatura, umidade)
    VALUES ('DHT11', 25.50, 60.00)
    """)

    # INSERIR PROJETO
    cursor.execute("""
    INSERT INTO Projetos
    (titulo, nome_projeto, data_projeto, versao)
    VALUES (
    'INDD - MANUFATURA DIGITAL 2026/2',
    'CyberFab Automation',
    '2026-10-04',
    1
    )
    """)

    # MAPEAMENTO DOS PINOS
    pinos = [
        (1, 'Alimentação Geral', 'Energia', '5V / VIN', 'VIN', None, 'Alimentação DC (5V)', 'Entrada de energia principal da placa', 'Tensão recomendada: 5V regulado externo (fonte industrial)'),
        (1, 'Alimentação Geral', 'Aterramento', 'GND', 'GND', None, 'Referência 0V', 'Aterramento comum do circuito', 'Unificar GND do ESP32 com fonte de atuadores e sensores'),
        (1, 'Alimentação Geral', 'Energia', '3V3', 'V', None, 'Alimentação DC (3V)', 'Saída alimentação', None),
        (1, 'Umidade/Temperatura', 'Sensor DHT22', 'SDA', 'GPIO 21', 'PINO 33', 'I2C (SDA)', 'Comunicação de dados do display de status', 'Exibe métricas de produção e alarmes em tempo real'),
        (1, 'Servo motor SG90', 'Servo motor (PWM) (MG90D)', 'PWM', 'GPIO 22', 'PINO 36', 'I2C (SCL)', 'Clock do barramento I2C', 'Compartilhado com sensor de telemetria de energia'),
        (1, 'Controle de Movimento', 'Ponte H ENA lado direito (L298N)', 'ENABLE A', 'GPIO 25', None, 'Saída Digital (PWM/Pulso)', 'Pulso de passo do motor do Eixo X', 'Frequência determina a velocidade de deslocamento'),
        (1, 'Controle de Movimento', 'Ponte H IN1 lado direito (L298N)', 'IN1', 'GPIO 26', None, 'Saída Digital', 'Direção de rotação do Eixo X', 'Nível HIGH/LOW para sentido horário/anti-horário'),
        (1, 'Controle de Movimento', 'Ponte H IN2 lado direito (L298N)', 'IN2', 'GPIO 27', None, 'Saída Digital (PWM/Pulso)', 'Pulso de passo do motor do Eixo Y', 'Frequência determina a velocidade de deslocamento'),
        (1, 'Controle de Movimento', 'Ponte H IN3 lado esquerdo (L298N)', 'IN3', 'GPIO 14', None, 'Saída Digital', 'Habilitação/Desabilitação dos drivers', 'Ativo em nível LOW'),
        (1, 'Controle de Movimento', 'Ponte H IN4 lado esquerdo (L298N)', 'IN4', 'GPIO 12', None, None, None, None),
        (1, 'Controle de Movimento', 'Ponte H ENB lado esquerdo (L298N)', 'ENABLE B', 'GPIO 33', None, 'Saída Digital', 'Direção de rotação do Eixo Y', 'Nível HIGH/LOW para sentido'),
        (1, 'Sensores Industriais', 'Fim de Curso garfo superior (REED RELE)', 'NO (normalmente NA)', 'GPIO 34', None, 'Entrada Digital (GPI)', 'Detecção de posição inicial (Home X)', 'Pino exclusivo de entrada. Requer resistor pull-up externo'),
        (1, 'Sensores Industriais', 'Fim de Curso garfo inferior (REED RELE)', 'NO (normalmente NA)', 'GPIO 35', None, 'Entrada Digital (GPI)', 'Detecção de posição inicial (Home Y)', 'Pino exclusivo de entrada. Requer resistor pull-up externo'),
        (1, 'Segurança Industrial', 'Botão Parada de Emergência', 'Contato NO', 'GPIO 39 (VN)', None, 'Entrada Digital / Interrupção', 'Interrupção imediata de segurança (E-Stop)', 'Pino exclusivo de entrada'),
        (1, 'RFID MISO', 'RFID (RC522)', 'MISO', 'GPIO 19', 'PINO 31', 'SPI (MISO)', None, 'Monitoramento térmico de extrusora/ferramenta'),
        (1, 'RFID SCK', 'RFID (RC522)', 'SCK', 'GPIO 18', 'PINO 30', 'SPI (SCK)', None, 'Barramento SPI'),
        (1, 'RFID SS', 'RFID (RC522)', 'SS', 'GPIO 5', 'PINO 29', 'SPI/SS', 'Habilitação da leitura do MAX6675', 'Ativo em nível LOW'),
        (1, 'RFID MOSI', 'RFID MOSI (RC522)', 'MOSI', 'GPIO 23', 'PINO 37', 'SPI/MOSI', None, None),
        (1, 'RFID RST', 'RFID RST (RC522)', 'RST', 'GPIO 13', 'PINO 20', 'RST', 'Acionamento do Spindle / Ferramenta Principal', 'Isolado por optoacoplador para evitar ruído magnético'),
        (1, 'Buzzer', 'Buzzer (PWM)', 'PWM', 'GPIO 15', 'PINO 23', 'Saída Digital', 'Indicador visual: Máquina em Execução', 'Aciona lâmpada verde da torre status'),
        (1, 'LED (yellow)', 'LED direito', 'LED amarelo', 'GPIO 4', None, 'Saída Digital', 'Indicador visual/sonoro: Alarme / Parada', 'Aciona lâmpada vermelha / buzzer de alerta'),
        (1, 'Radar Trigger', 'Sensor Ultrasonic (HC-SR04)', 'Trigger', 'GPIO 16', None, 'UART RX', 'Recepção de dados Modbus RTU', 'Conexão com CLP / Inversor de frequência industrial'),
        (1, 'Radar Echo', 'Transceiver RS485 (HC-SR04)', 'Echo', 'GPIO 17', None, 'UART TX', 'Transmissão de dados Modbus RTU', 'Comunicação serial para rede industrial de campo'),
        (1, 'LED (yellow)', 'LED esquerdo', 'LED amarelo', 'GPIO 32', None, 'Saída Digital', 'Controle de direção Half-Duplex RS485', 'HIGH = Transmitindo / LOW = Recebendo'),
        (1, 'LED (green)', 'LED-Maquina ligado', 'LED verde', 'GPIO 2', None, 'Saída Digital', 'Status de conectividade Wi-Fi / Heartbeat', 'LED integrado na placa ESP32 DevKit V1')
    ]

    cursor.executemany("""
    INSERT INTO Mapeamento_Pinos
    (id_projeto, modulo_shield, subsistema, pino_shield,
    pino_esp32, pino_fisico, tipo_sinal_protocolo,
    funcao_projeto, observacoes_requisitos)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
    """, pinos)

    # SALVAR DADOS
    conexao.commit()

    print("Todos os dados foram cadastrados!")

    # CONSULTAR TODAS AS TABELAS
    tabelas = [
        "Operadores",
        "Cargas",
        "Movimentacoes",
        "Informacoes_Tecnicas",
        "Componentes_Kit",
        "Funcionamento",
        "Leituras_Ambientais",
        "Projetos",
        "Mapeamento_Pinos"
    ]

    for tabela in tabelas:
        print("\n========== " + tabela + " ==========")

        cursor.execute("SELECT * FROM " + tabela)

        resultados = cursor.fetchall()

        for linha in resultados:
            print(linha)

    print("\nCYBERFAB AUTOMATION EXECUTADO COM SUCESSO!")

except Error as erro:
    print("Erro ao executar:", erro)

finally:
    if 'cursor' in locals():
        cursor.close()

    if 'conexao' in locals() and conexao.is_connected():
        conexao.close()
        print("Conexao encerrada.")
