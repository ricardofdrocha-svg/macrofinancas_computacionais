
def reader():
    i = 0
    parcelas = []
    while i < 2:
        parcelas.append(float(input(f"Digite a parcela {i+1}: ")))
        i+=1
    print("Digite a operação aritmética que você quer executar")
    operacao = input(f"""Digite
    '+' para adição
    '-' para subtração
    '*' para multiplicação
    '/' para divisão"""
    
        )
    dados = parcelas.append(operacao)
    return parcelas



def writer():
    """RN001 - O resultado deve ser apresentado no monitor de vídeo."""
    pass


def writer_db():
    """RN002 - O resultado deve ser gravado em um arquivo csv padrão."""
    pass
    