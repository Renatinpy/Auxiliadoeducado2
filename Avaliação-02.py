import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

st.title("*Monitoramento da empresa IANES*")
st.markdown("<div style='text-align: center;'><img src='https://i.postimg.cc/0jhpSp2y/coruja.png' width='150'></div>", unsafe_allow_html=True)

arquivo=st.file_uploader('**Insira um arquivo CSV para ingressar no site**')
nmarquivo ='Dados.csv'

if arquivo is not None and arquivo.name.endswith('.csv'):
    df =pd.read_csv(arquivo, sep=",", on_bad_lines="skip")
    df.columns=df.columns.str.strip()

    aba1,aba2=st.tabs(['Editar Dados', 'Análises'])

    with aba1:
        st.write("Edite os dados abaixo (todas as colunas):")
        dfeditado =st.data_editor(df, use_container_width=True, num_rows="dynamic", key='editordados')
        if st.button("Salvar e mostrar dados atualizados", key='botaosalvar'):
            dfeditado.to_csv(nmarquivo, index=False)
            st.success(f"Edições salvas em: {nmarquivo}")
            st.dataframe(dfeditado)

    with aba2:
        st.header("Análises")
        dfanalise = pd.read_csv(nmarquivo)
        dfanalise.columns = dfanalise.columns.str.strip()

        escolha = st.radio('Selecione a análise desejada', ['Produção diária por máquina','Taxa de defeitos (%) por máquina','Eficiência diária por máquina'], key='radio_analise')

        if escolha =='Produção diária por máquina':
            maquinas =dfanalise['Máquina'].unique().tolist()
            maquinaselecionada = st.selectbox('Selecione a máquina', maquinas, key='select_maquina_producao')
            dfmaquina= dfanalise[dfanalise['Máquina'] == maquinaselecionada]
            totalproduzido= dfmaquina['Peças Produzidas'].sum()
            st.write(f"Total produzido: {totalproduzido}")
            fig, ax =plt.subplots()
            dfmaquina.groupby('Data')['Peças Produzidas'].sum().plot(kind='bar', ax=ax, color='green')
            ax.set_ylabel('Produção')
            ax.set_title(f'Produção diária {maquinaselecionada}')
            st.pyplot(fig)

        elif escolha == 'Taxa de defeitos (%) por máquina':
            maquinas = dfanalise['Máquina'].unique().tolist()
            maquinaselecionada = st.selectbox('Selecione a máquina', maquinas, key='select_maquina_defeitos')
            dfmaquina = dfanalise[dfanalise['Máquina'] == maquinaselecionada]
            total = dfmaquina['Peças Produzidas'].sum()
            defeitos = dfmaquina['Peças Defeituosas'].sum()
            if total > 0:
                taxa = (defeitos / total) * 100
            else:
                taxa = 0
            st.write(f"Taxa de defeitos: {taxa:.2f}%")
            st.write(f"Total de peças defeituosas: {defeitos}")
            fig, ax = plt.subplots()
            dfmaquina.groupby('Data')['Peças Defeituosas'].sum().plot(kind='bar', ax=ax, color='red')
            ax.set_ylabel('Peças Defeituosas')
            ax.set_title(f'Defeitos por dia {maquinaselecionada}')
            st.pyplot(fig)

        elif escolha == 'Eficiência diária por máquina':
            dfanalise['Eficiência (%)'] = ((dfanalise['Peças Produzidas'] - dfanalise['Peças Defeituosas']) / dfanalise['Peças Produzidas']) * 100
            eficiencia = dfanalise.groupby(['Data', 'Máquina'])['Eficiência (%)'].mean().unstack()
            st.write("Eficiência diária por máquina:")
            st.dataframe(eficiencia)
            fig, ax = plt.subplots(figsize=(10, 5))
            eficiencia.plot(kind='line', marker='o', ax=ax)
            ax.set_ylabel('Eficiência (%)')
            ax.set_xlabel('Data')
            ax.set_title('Eficiência diária por máquina')
            ax.legend(title='Máquina')
            st.pyplot(fig)

            alertas = dfanalise[(dfanalise['Eficiência (%)'] < 90) | (dfanalise['Peças Produzidas'] < 80)]
            if not alertas.empty:
                st.error('ATENÇÃO! Máquinas com baixa eficiência:')
                st.dataframe(alertas)
            else:
                st.success('Nenhum problema. As máquinas estão normais.')

elif arquivo is not None:
    st.error('ERRO. Escolha um arquivo .csv')