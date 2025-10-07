import { app } from "scripts/app.js";
import { BaseNode } from "rgthree/common/base_node.js";
import { rgthree } from "rgthree/common/rgthree.js";
import { getLoras } from "rgthree/common/shared_utils.js"

const loras = getLoras();

class LoraLoaderStackNode extends BaseNode {
    constructor(title = LoraLoaderStackNode.title) {
        super(title);
    }

    onConstructed() {
        this.updateLoraSlots();
    }

    updateLoraSlots() {
        let currentLoras = 0;
        let lastLora = 0;
        for (let i = 0; i < this.widgets.length; i++) {
            if (this.widgets[i].name.startsWith("lora_")) {
                currentLoras++;
                if (this.widgets[i].value !== "None") {
                    lastLora = currentLoras;
                }
            }
        }

        let totalLoras = Math.max(4, lastLora + 1);

        if (currentLoras !== totalLoras) {
            // Add or remove widgets
            if (currentLoras < totalLoras) {
                for (let i = currentLoras; i < totalLoras; i++) {
                    this.addLoraWidget(i + 1);
                }
            } else {
                for (let i = currentLoras; i > totalLoras; i--) {
                    this.removeLoraWidget(i);
                }
            }
        }
    }

    addLoraWidget(index) {
        this.addWidget("COMBO", `lora_${index}`, "None", (value) => {
            this.updateLoraSlots();
        }, { values: loras });
        this.addWidget("NUMBER", `strength_model_${index}`, 1.0, () => {}, { min: -10, max: 10, step: 0.01 });
        this.addWidget("NUMBER", `strength_clip_${index}`, 1.0, () => {}, { min: -10, max: 10, step: 0.01 });
    }

    removeLoraWidget(index) {
        for (let i = this.widgets.length - 1; i >= 0; i--) {
            if (this.widgets[i].name.endsWith(`_${index}`)) {
                this.widgets.splice(i, 1);
            }
        }
    }

    static onRegistered(nodeType) {
        // When a LoraLoaderStackNode is added, we want to customize it
        const onNodeAdded = app.graph._nodes_by_id[nodeType.comfyClass].prototype.onAdded;
        app.graph._nodes_by_id[nodeType.comfyClass].prototype.onAdded = function() {
            onNodeAdded?.apply(this, arguments);
            if (this.is(LoraLoaderStackNode)) {
                this.updateLoraSlots();
            }
        };

        const onConfigure = app.graph._nodes_by_id[nodeType.comfyClass].prototype.onConfigure;
        app.graph._nodes_by_id[nodeType.comfyClass].prototype.onConfigure = function() {
            onConfigure?.apply(this, arguments);
            if (this.is(LoraLoaderStackNode)) {
                this.updateLoraSlots();
            }
        };
    }
}

app.registerExtension({
    name: "rgthree.LoraLoaderStack",
    async beforeRegisterNodeDef(nodeType, nodeData, app) {
        if (nodeData.name === "Lora Loader Stack (rgthree)") {
            nodeType.prototype = LoraLoaderStackNode.prototype;
            nodeType.type = "LoraLoaderStackNode";
            LoraLoaderStackNode.onRegistered(nodeType);
        }
    },
});