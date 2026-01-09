from functools import cache
from models.configurations.storage import BlobStorageSettings
from azure.storage.blob.aio import BlobServiceClient

@cache
def get_blob_service_client():
    """
    Get the BlobServiceClient object
    """
    settings = BlobStorageSettings()
    connection_string = settings.connection_string
    blob_service_client = BlobServiceClient.from_connection_string(connection_string)
    return blob_service_client

async def a_read_blob_content(container: str, filename: str) -> str:
    """
    Read content from a blob asynchronously
    """
    blob_service_client = get_blob_service_client()
    blob_client = blob_service_client.get_blob_client(container, filename)

    async with blob_client:
        try:
            # Controllo asincrono dell'esistenza del blob
            blob = await blob_client.download_blob()
            blob_content = await blob.readall()
            return blob_content.decode("utf-8")
        except Exception as e:
            # Log dell'errore per capire cosa è successo
            #print(f"Error while reading blob: {e}")
            return None

async def a_get_blob_content_from_container(container: str, filename: str):
    """
    Get a blob from a container
    """
    blob_service_client = get_blob_service_client()
    blob_client = blob_service_client.get_blob_client(container,
                                                      filename)
    async with blob_client:
        downloader = await blob_client.download_blob(max_concurrency=1)
        blob_text = await downloader.readall()
        try:
            text = blob_text.decode('utf-8')
        except UnicodeDecodeError:
            text = blob_text.decode('cp1252')
        await blob_client.close()
        return text