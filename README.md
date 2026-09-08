# Local-LLM-Scaffolding

> Disclaimer: This is an experimental repo. I'm not accepting contributions.

This LLM Scaffolding project tests different tooling and scaffolding approaches to make smaller model (4b-30b) outputs more reliable, and expand the models cababilities through heavy scaffolding.

## Current Status:
Working on legibility and setup.

## Architecture:

The Agent object is the most top-level object in the scaffolding apart from the loop.
The agent owns it's own:
 - Context
 - Tools
Both are instantiated inside the agent.
The Agent also controls it's own turn flow:
```
[User Message] 
 ↓
[Add User Msg to Context]
 ↓
[Generate Response]
 ↓
[ Tools in Response? ]→---[No]
 ↓                  ↑      ↓
[Yes]               \      |
 ↓                   \     |
[Add Assistant Msg]   \    |
 ↓                     |   |
[Execute tool]         |   |
 ↓                     |   |
[Add Tool Msg]         |   |
 ↓                     |   |
[Generate Response]→----   |
                           |
[ Add Assistant Msg ]←------
 ↓
[ Context Full? ]→--------
 ↓                       ↓
[Yes]                   [No]
 ↓                       ↓
[Display Context Full]   |
 ↓                       |
[ Return To User ]←-------

```

A Tool object is the interface between the agent and the tools.
When the tool object is created, it builds a list of tools based on the folders with `tool.py` files inside. The folder name dictates the tool name. If any part of the build fails (no definition.json, JSON error in said .json, import error, no `run()`) the tool is removed from the list and moves onto the next.

Here is a visual representation of how the tool loading works:

```
[TOOL HANDLER START]
 ↓
[For Tool Dir]←--------------------------------------
 ↓                                                  |
[Import Tool File]→-------[ERROR]---[Skip Tool]     |
 ↓                                   ↑              |
[Includes run()]→---------[No]→-------              |
 ↓                                   ↑              |
[definition.json Exists?]→[No/ERROR]→-              |
 ↓                                                  |
[Add Tool To List]                                  |
 ↓                                                  |
[Load Prompt Injection (Reccomended, not required)]→-
```

The Context Manager object is exactly that, it manages the data flow into the sacred context. Keeping the context organized, while not bloating that logic across the scaffolding. It includes functions to (re)build the system prompt, add messages (assistant, user, tool), and compact the history.

it includes a `full_context` and  `working_context`. The `working_context` is made to be compacted, the `full_context` should be a full lossless record of the chat history.

Everything in this manager is straightforward with the exception of compaction. Compaction works with a copy of the context, and with a smaller model(which allows longer context lengths on constrained hardware). The actual compaction quality is dictated by the compaction prompt, pulled from the `general_compaction.md` file. 

The compaction prompt explicitly directs the model to keep certain pieces of the conversation verbatim while summarizing all other parts. This generally results in a 3-5k token summary/report.

Here's a visual representation of the compaction mechanism:

```
[System Msg] [Conversation History] [Second-to-last Msg] [Last Msg]
 |            |                      |                    |
 |           [Generate Summary]      |                    |
 ↘            ↙                      /                    |
[Append to System Msg]              /                     |
 ↓                                 ↙                      |
[New System Msg] [Second-to-last Msg] [Last Msg]←----------
```

## Usage:

*WORK IN PROGRESS*

As of right now, there is no official UI, as i am trying to finalize the backend to get the loop to a stable and predictable state. The entry point for the program is:

`src/local_llm_scaffolding/main.py`

### For Web Search
You will need to setup a docker or podman instance of searxng running locally, currently it looks at `http://0.0.0.0:8888/`, with no exposed config for changing where it points yet.

### You will need to create/modify a few files to run successfully:

#### memory.md
 * You'll need a memory file in `/src/local_llm_scaffolding/config/agent/` named `memory.md`.
    - This is a memory file injected raw into the system prompt, this will be depreciated in the future for a more dynamic memory system.

#### cfg.json
 * after first launch, a config file will be created with default parameters, if one is not found. Here is an example of the config and the definitions if you would like to modify and test:
```json
{
"general": {
    "logger_config": "agent/logger_config.json", 
    "user": "Name Here"
    }, 
"server": {
    "ip": "0.0.0.0", 
    "port": "8080", 
    "exec": "./llama/llama.cpp.sh", 
    "args": ["--models-preset", "llama/models/config.ini",
        "--models-max", "1", 
        "-ngl", "99", 
        "-ctk", "q8_0", 
        "-ctv", "q8_0", 
        "-np", "1"]
        }, 
"agent": {
    "system_prompt": "agent/system_prompt.md", 
    "memory_file": "agent/memory.md"
    }, 
"context": {
    "placeholder": null
    }
}
```

 - logger_config: Specifies the location of the logger configuration file. Leave as default.
 - user: The name the llm will refer to the user as.
 - ip: the ip used to communicate with the llama-server instance.
 - port: the port used to communicate with the llama-server instance.
 - exec: the location of the llama-server binary or launch script.
 - args: a list of arguments to be fed to llama-server. It will be used in a subprocess call, so keep that in mind when it comes to formatting.
 - system_prompt: Location of your system prompt file.
 - memory_file: Location of your memory file.

#### Llama.cpp
Inside the `llama/build/` directory, sits an `update.sh` script. This is meant to just build the llama.cpp llama-server binary and it's dependencies, move them to the `llama/build/bin` folder, and clean up the build files. This will be the binary that the program will use, but all thats needed is for you to build.
> Comments have been added to the file to denote where you can modify build flags for your hardware configuration.

#### Models
Models need to be placed into the `llama/models/` directory. *I* am using the Qwen3.6/3.5 models, just because they seem more competant for tool calling, but realistically you can use whichever. just note that my prompts and tooling methods are tailored to those models.

After copying the `.gguf` to the models folder, you need to modify the `llama/models/config.ini` with your model's preferred parameters. there are 4 model specs in there by default, it has not been added yet, but there's meant to be a thinking and non-thinking varient for a 'default' (main chat) model, and a 'mini' (tool-use/agentic) model.

Currently it only uses the `default_thinking` model.

If you wish for one model to share all tasks, just make the directories all point to the same model.

