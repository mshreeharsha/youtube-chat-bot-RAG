import os
from youtube_transcript_api import YouTubeTranscriptApi, TranscriptsDisabled
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEndpointEmbeddings, HuggingFaceEndpoint, ChatHuggingFace
from langchain_core.runnables import RunnableParallel, RunnablePassthrough, RunnableLambda, RunnableSequence
from langchain_core.output_parsers import StrOutputParser
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import PromptTemplate
from dotenv import load_dotenv

_initial_setup_done = False
kb_created = False
vid = ""

def document_ingestion(id):
    try:
        video_id = id
        ytApi = YouTubeTranscriptApi()
        transcript_list = ytApi.fetch(video_id, languages=["en", "en-US", "en-GB", "en-IN", "hi", "hi-IN"]).to_raw_data()

        transcript = " ".join(chunk["text"] for chunk in transcript_list)
        return transcript

    except TranscriptsDisabled:
        raise Exception("No captions available for this video.")

def text_splitting(transcript):
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    chunks = splitter.create_documents([transcript])
    return chunks

def create_vector_store(chunks):
    vector_store = FAISS.from_documents(chunks, embeddingModel)
    return vector_store

def create_retriever(vector_store):
    retriever = vector_store.as_retriever(search_type="similarity", search_kwargs={"k": 4})
    return retriever

def initial_setup():
    global _initial_setup_done, model, embeddingModel, parser
    try:
        if not _initial_setup_done:
            print("initial_setup is done")
            load_dotenv()

            llm = HuggingFaceEndpoint(
                repo_id='openai/gpt-oss-20b',
                task='text-generation',
                huggingfacehub_api_token=os.getenv('HUGGINGFACEHUB_API_TOKEN')
            )
            model = ChatHuggingFace(llm=llm)

            embeddingModel = HuggingFaceEndpointEmbeddings(
                huggingfacehub_api_token=os.getenv("HUGGINGFACEHUB_API_TOKEN"),
                model="sentence-transformers/all-MiniLM-L6-v2",
            )
            parser = StrOutputParser()
            _initial_setup_done = True 
    except Exception as e:
        raise Exception(e)

def create_kb(video_id):
    global kb_created,retriever, vid
    if not kb_created or vid!=video_id:
        transcript = document_ingestion(video_id) #"YCyjgM2xtN4"
        chunks = text_splitting(transcript)
        vector_store = create_vector_store(chunks)
        retriever = create_retriever(vector_store)
        kb_created = True
        print("kb is created!!")
        vid=video_id

def get_response(question):
    try:
        def generateContextFromDocuments(retrieved_docs):
            context_text = "\n\n".join(doc.page_content for doc in retrieved_docs)
            return context_text
        
        prompt = PromptTemplate(
            template="""
            You are a helpful assistant.
            Answer ONLY from the provided transcript context.
            If the context is insufficient, just say you don't know.

            {context}
            Question: {question}
            """,
            input_variables = ['context', 'question']
        )

        retrievalParallelChain = RunnableParallel({
            'context':RunnableSequence(retriever, RunnableLambda(generateContextFromDocuments)),
            'question':RunnablePassthrough()
        })

        responseGenerationChain = RunnableSequence(prompt, model, parser)
        finalChain = retrievalParallelChain | responseGenerationChain
        response = finalChain.invoke(question)
        return response
    except Exception as e:
        raise Exception(e)

# if __name__ == "__main__":
#     initial_setup()
    