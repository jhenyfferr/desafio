import mysql.connector
from mysql.connector import Error

# --- Configurações do Banco de Dados ---
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '1234',
    'database': 'empresa_db'  # Nome do banco de dados
}

def setup_database():
    """Cria o banco de dados e a tabela de funcionários se não existirem."""
    try:
        # Conecta ao MySQL sem especificar o banco de dados
        conn = mysql.connector.connect(
            host=DB_CONFIG['host'],
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password']
        )
        cursor = conn.cursor()
        
        # Cria o banco de dados se ele não existir
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_CONFIG['database']} DEFAULT CHARACTER SET 'utf8'")
        print(f"Banco de dados '{DB_CONFIG['database']}' verificado/criado com sucesso.")
        
        cursor.close()
        conn.close()

        # Conecta ao banco de dados específico
        conn = criar_conexao()
        cursor = conn.cursor()

        # Cria a tabela se ela não existir
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS funcionarios (
                id INT AUTO_INCREMENT PRIMARY KEY,
                nome VARCHAR(255) NOT NULL,
                cargo VARCHAR(255) NOT NULL,
                salario DECIMAL(10, 2) NOT NULL
            )
        ''')
        print("Tabela 'funcionarios' verificada/criada com sucesso.")
        
        conn.commit()
        cursor.close()
        conn.close()

    except Error as e:
        print(f"Erro durante a configuração inicial do banco de dados: {e}")
        exit() # Sai se não conseguir configurar o banco

def criar_conexao():
    """Cria e retorna uma conexão com o banco de dados."""
    try:
        conexao = mysql.connector.connect(**DB_CONFIG)
        return conexao
    except Error as e:
        print(f"Erro ao conectar ao banco de dados: {e}")
        return None

def criar_funcionario(conexao):
    """Adiciona um novo funcionário ao banco de dados."""
    try:
        nome = input("Digite o nome do funcionário: ")
        cargo = input("Digite o cargo do funcionário: ")
        salario = float(input("Digite o salário do funcionário: "))

        cursor = conexao.cursor()
        query = "INSERT INTO funcionarios (nome, cargo, salario) VALUES (%s, %s, %s)"
        valores = (nome, cargo, salario)
        
        cursor.execute(query, valores)
        conexao.commit()
        
        print(f"Funcionário '{nome}' adicionado com sucesso! ID: {cursor.lastrowid}")

    except ValueError:
        print("Erro: Salário deve ser um número.")
    except Error as e:
        print(f"Erro ao criar funcionário: {e}")
    finally:
        if 'cursor' in locals() and cursor:
            cursor.close()

def listar_funcionarios(conexao):
    """Lista todos os funcionários cadastrados."""
    try:
        cursor = conexao.cursor()
        cursor.execute("SELECT id, nome, cargo, salario FROM funcionarios")
        funcionarios = cursor.fetchall()

        if not funcionarios:
            print("Nenhum funcionário cadastrado.")
            return

        print("\n--- Lista de Funcionários ---")
        for id, nome, cargo, salario in funcionarios:
            print(f"ID: {id}, Nome: {nome}, Cargo: {cargo}, Salário: R${salario:.2f}")
        print("----------------------------")

    except Error as e:
        print(f"Erro ao listar funcionários: {e}")
    finally:
        if 'cursor' in locals() and cursor:
            cursor.close()

def atualizar_funcionario(conexao):
    """Atualiza os dados de um funcionário existente."""
    try:
        id_func = int(input("Digite o ID do funcionário que deseja atualizar: "))
        
        print("Deixe em branco para não alterar o campo.")
        nome = input(f"Novo nome: ")
        cargo = input(f"Novo cargo: ")
        salario_str = input(f"Novo salário: ")

        cursor = conexao.cursor()
        
        # Busca os valores atuais para usar como padrão
        cursor.execute("SELECT nome, cargo, salario FROM funcionarios WHERE id = %s", (id_func,))
        resultado = cursor.fetchone()
        if not resultado:
            print(f"Erro: Funcionário com ID {id_func} não encontrado.")
            return

        nome_atual, cargo_atual, salario_atual = resultado

        # Define os novos valores, mantendo os antigos se a entrada for vazia
        novo_nome = nome if nome else nome_atual
        novo_cargo = cargo if cargo else cargo_atual
        novo_salario = float(salario_str) if salario_str else salario_atual

        query = "UPDATE funcionarios SET nome = %s, cargo = %s, salario = %s WHERE id = %s"
        valores = (novo_nome, novo_cargo, novo_salario, id_func)
        
        cursor.execute(query, valores)
        conexao.commit()

        if cursor.rowcount > 0:
            print(f"Dados do funcionário ID {id_func} atualizados com sucesso!")
        else:
            print(f"Nenhuma alteração realizada para o funcionário com ID {id_func}.")

    except ValueError:
        print("Erro: ID deve ser um número inteiro e salário um número.")
    except Error as e:
        print(f"Erro ao atualizar funcionário: {e}")
    finally:
        if 'cursor' in locals() and cursor:
            cursor.close()


def deletar_funcionario(conexao):
    """Deleta um funcionário do banco de dados."""
    try:
        id_func = int(input("Digite o ID do funcionário que deseja deletar: "))
        
        cursor = conexao.cursor()
        query = "DELETE FROM funcionarios WHERE id = %s"
        
        cursor.execute(query, (id_func,))
        conexao.commit()

        if cursor.rowcount > 0:
            print(f"Funcionário com ID {id_func} deletado com sucesso!")
        else:
            print(f"Erro: Funcionário com ID {id_func} não encontrado.")

    except ValueError:
        print("Erro: ID deve ser um número inteiro.")
    except Error as e:
        print(f"Erro ao deletar funcionário: {e}")
    finally:
        if 'cursor' in locals() and cursor:
            cursor.close()

def menu():
    """Exibe o menu principal e gerencia a interação do usuário."""
    # Garante que o banco e a tabela existam antes de começar
    setup_database()
    
    while True:
        print("\n--- Sistema de Gerenciamento de Funcionários ---")
        print("1. Adicionar Funcionário")
        print("2. Listar Funcionários")
        print("3. Atualizar Funcionário")
        print("4. Deletar Funcionário")
        print("5. Sair")
        
        escolha = input("Escolha uma opção: ")

        conexao = criar_conexao()
        if not conexao:
            print("Não foi possível conectar ao banco de dados. Tente novamente mais tarde.")
            continue # Volta para o início do loop

        if escolha == '1':
            criar_funcionario(conexao)
        elif escolha == '2':
            listar_funcionarios(conexao)
        elif escolha == '3':
            atualizar_funcionario(conexao)
        elif escolha == '4':
            deletar_funcionario(conexao)
        elif escolha == '5':
            print("Saindo do sistema...")
            break
        else:
            print("Opção inválida. Tente novamente.")
        
        if conexao and conexao.is_connected():
            conexao.close()
        
        input("\nPressione Enter para continuar...")


if __name__ == "__main__":
    menu()
