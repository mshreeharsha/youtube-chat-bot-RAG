# Youtube Chat Bot
This chat bot allows you to chat with the youtube video that u are watching currently on the browser tab.
This chat bot is available as a Chrome Extension.

The chat bot is internally a Retrieval Augmented Generation Model(RAG) that uses the youtube video's transcript as Knwledge base and uses Hugging face API models for LLM.

## To run the application:
1. Click Extension icon on the browser -> Manage Extensions -> Turn on Developer mode -> Load Unpacked -> Upload the **extenion** folder.
2. Create Docker Image 
```
cd chatbotRAG
docker build -t <any name to image> .
```
3. Start the container
```
docker run -p 5000:5000 <name of the image>
```