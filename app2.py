import streamlit as st
import requests
import pandas as pd
from datetime import datetime

# Configurações da API
API_KEY = "T8K3C6h5cA8kbKkC21zXpxDI7yJpnV5d"
BASE_URL = "https://api.nytimes.com/svc/topstories/v2"

# Título e descrição da API
st.title("📰 Principais Notícias do New York Times")
st.markdown("""
Esta aplicação consome a API gratuita do New York Times para exibir as principais histórias do dia.  
A API fornece artigos jornalísticos em JSON, incluindo título, resumo, autor e imagens.  

Seções disponíveis: Home, Arts, Business, Politics, Sports, Technology.  
Documentação: [developer.nytimes.com](https://developer.nytimes.com/docs/top-stories-product/1/overview)
""")

# Seções da API
sections = ["home", "arts", "business", "politics", "sports", "technology"]
selected_section = st.selectbox("Escolha uma seção de notícias:", sections)

# Explicação das seções
sections_descriptions = {
    "home": "📰 Notícias gerais e destaques da atualidade.",
    "arts": "🎭 Cultura, artes visuais, teatro, cinema e mais.",
    "business": "💼 Economia, mercado financeiro e negócios.",
    "politics": "🏛️ Política nacional e internacional.",
    "sports": "⚽ Esportes variados, resultados e destaques.",
    "technology": "💻 Inovações, startups e ciência."
}

st.info(sections_descriptions[selected_section])

# Botão para buscar notícias
if st.button("Buscar Notícias"):
    with st.spinner("Carregando artigos..."):
        # Consumir API
        url = f"{BASE_URL}/{selected_section}.json"
        params = {"api-key": API_KEY}
        response = requests.get(url, params=params)
        
        if response.status_code == 200:
            data = response.json()
            results = data.get("results", [])
            
            if results:
                # Preparar dados
                articles_data = []
                for article in results[:5]:  # Limitar a 5 artigos
                    updated_date = article.get("updated_date", None)
                    if updated_date:
                        try:
                            data_str = datetime.fromisoformat(updated_date.replace("Z", "+00:00")).strftime("%Y-%m-%d %H:%M")
                        except Exception:
                            data_str = "Data não disponível"
                    else:
                        data_str = "Data não disponível"
                    
                    articles_data.append({
                        "Título": article.get("title", "N/A"),
                        "Resumo": (article.get("abstract", "N/A")[:100] + "...") if article.get("abstract") else "N/A",
                        "Autor": article.get("byline", "N/A"),
                        "Data": data_str,
                        "URL": article.get("url", "N/A"),
                        "Imagem": next((item.get("url") for item in article.get("multimedia", []) if item.get("format") == "superJumbo"), None)
                    })
                
                df = pd.DataFrame(articles_data)
                
                # Exibir tabela
                st.subheader(f"📊 Tabela de artigos da seção '{selected_section.title()}'")
                st.dataframe(df[["Título", "Resumo", "Autor", "Data"]], use_container_width=True)
                
                # Resumo detalhado
                st.subheader("📖 Resumo dos Artigos")
                for article in articles_data:
                    st.markdown(f"""
                    ### {article['Título']}
                    **Autor:** {article['Autor']}  
                    **Data:** {article['Data']}  

                    {article['Resumo']}  
                    🔗 [Leia mais]({article['URL']})
                    """)
                    if article["Imagem"]:
                        st.image(article["Imagem"], use_column_width=True)
                    st.markdown("---")
                
                # Métricas
                st.metric("Total de artigos disponíveis", len(results))
            else:
                st.warning("Nenhum artigo encontrado para esta seção.")
        else:
            st.error(f"Erro na API: Status {response.status_code}. Verifique a chave ou conexão. Resposta: {response.text[:200]}...")
# Rodapé
st.markdown("---")
st.markdown("Projeto desenvolvido com **Streamlit** e **Requests**. Fonte: New York Times API.")