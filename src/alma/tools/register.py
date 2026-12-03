
from alma.tools.web_search_tool import web_search
from alma.tools.web_reader_tool import web_page_reader
from alma.memory.memory_store_tool import memory_store
from alma.memory.memory_retrieve_tool import memory_retrieve


# Central registry of tools available to ALma's orchestrator.
TOOLS = [
    web_search,
    web_page_reader,
    memory_store,
    memory_retrieve,
]
