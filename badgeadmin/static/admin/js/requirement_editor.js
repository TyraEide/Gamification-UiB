window.RequirementEditor = {
    init(container, config, inputName) {
        container.innerHTML = `
            <div>
                <button id="id_badge_requirement" type="button">Add requirement</button>
            </div>
            <input type="hidden" name="${inputName}" id="id_requirement_json">
        `;

        
        document.addEventListener("DOMContentLoaded", () => {
            const initial = container.parentNode.querySelector("#initial-id_badge_requirement");
            initialJson = JSON.parse(initial.value);
            populateRequirement(initialJson);
        });

        const addRequirement = container.querySelector("#id_badge_requirement");
        const input = container.querySelector("#id_requirement_json");
        const form = container.closest("form");
        form.addEventListener("submit", buildAndAttachRequirementsJSON);
        addRequirement.addEventListener("click", addNewRequirement);
        
        let numRequirements = 0;
        let numCategories = 0;
        let numFilters = 0;
        let numConditions = 0;
        let numValueContainers = 0;
        let numValues = 0;

        function addNewRequirement(event) {
            numRequirements++;
            numCategories++;
            addRequirement.insertAdjacentHTML("beforebegin", 
                `
                <div id=requirement_${numRequirements} class="requirement">
                    <div class="requirement-header">
                        <span class="requirement-label"></span>
                    </div>
                    <div class="requirement-row">
                        <label for="category_${numCategories}">Select category:</label>
                        <select id="category_${numCategories}" class="category">
                            <option value selected>---</option>
                        </select>
                    </div>
                </div>
                `
            );
            const requirement = container.querySelector(`#requirement_${numRequirements}`);
            const category = requirement.querySelector(`#category_${numCategories}`);
            for (const [key, value] of Object.entries(config.categories)) {
                category.innerHTML += `<option value=${key}>${value.display_name}</option>`;
            }

            category.addEventListener("change", categoryChanged);
            renumberRequirements();
        };

        function categoryChanged(event) {
            const category = event.target;
            const categoryContainer = category.parentNode
            const requirementLabel = categoryContainer.parentNode.querySelector(".requirement-label")
            let filter = categoryContainer.parentNode.querySelector(".filter");
            
            if (category.value) {
                if (!filter) {
                    numFilters++;
                    categoryContainer.insertAdjacentHTML("afterend", 
                        `
                        <div class="requirement-row">
                        <label for="filter_${numFilters}">Select filter:</label>
                        <select id="filter_${numFilters}" class="filter"></select>
                        </div>
                        `
                    );
                    filter = categoryContainer.parentNode.querySelector(".filter");
                    
                    requirementLabel.parentNode.insertAdjacentHTML("beforeend",
                        `<button id="add_filter_${numRequirements}" type="button">Add filter</button>`
                    )
                }
                filter.innerHTML = "<option value selected>---</option>";
                for (const [key, value] of Object.entries(config.categories[category.value].filters)) {
                    filter.innerHTML += `<option value=${key}>${value.display_name}</option>`;
                }
                filter.addEventListener("change", filterChanged);
            } else {
                if (filter) {
                    categoryContainer.parentNode.remove();
                    renumberRequirements();
                }
            }
        };

        function filterChanged(event) {
            const filter = event.target;
            const filterContainer = filter.parentNode;
            let category = filterContainer.parentNode.querySelector(".category");
            let condition = filterContainer.parentNode.querySelector(".condition")

            if(filter.value) {
                if (!condition) {
                    numConditions++;
                    filterContainer.insertAdjacentHTML("afterend",
                        `
                        <div class="requirement-row">
                        <label for="condition_${numConditions}">Select condition:</label>
                        <select id="condition_${numConditions}" class="condition"></select>
                        </div>
                        `
                    );
                    condition = filterContainer.parentNode.querySelector(".condition");
                }
                condition.innerHTML = "<option value selected>---</option>";
                for (const [key, value] of Object.entries(config.categories[category.value].filters[filter.value].conditions)) {
                    condition.innerHTML += `<option value=${key}>${value.display_name}</option>`
                }
                condition.addEventListener("change", conditionChanged);
            } else {
                if (condition) {
                    condition.parentNode.remove();
                }
            }
        }

        async function conditionChanged(event) {
            const condition = event.target;
            const conditionContainer = condition.parentNode;
            let category = conditionContainer.parentNode.querySelector(".category");
            let filter = conditionContainer.parentNode.querySelector(".filter");
            let values = conditionContainer.parentNode.querySelector(".values");

            if(condition.value) {
                if(!values) {
                    numValueContainers++;
                    conditionContainer.insertAdjacentHTML("afterend",
                        `
                        <div class="requirement-row">
                        <span class="values-label">Select values:</span>
                        <div id="values_${numValueContainers}" class="values"></div>
                        </div>
                        `
                    )
                    values = conditionContainer.parentNode.querySelector(".values");
                }

                values.innerHTML = "";
                const conditionInfo = config.categories[category.value].filters[filter.value].conditions[condition.value];
                const fields = conditionInfo.fields
                const type = conditionInfo.type
                for (let i = 0; i < fields; i++) {
                    numValues++
                    if (type == "object") {
                        values.innerHTML += `<select id="value_${numValues}" class="value"><option value select>---</option></select>`
                        // Lag select felt med value.model som alternativer
                        const res = await fetch(`/gamification/get_model_objects/${condition.value}`);
                        const data = await res.json();

                        value_select = values.querySelector(".value");
                        data.results.forEach(obj => {
                            value_select.innerHTML += `<option value=${obj.id}>${obj.display_name}</option>`;
                        });
                        
                    }
                    else {
                        // Lag inputfelt med value.type som type
                        values.innerHTML += `<input type="${type}" id="value_${numValues}" class="value"></input>`
                    }
                }
            }
            condition.dispatchEvent(new Event("condition-ready"));
        }

        function renumberRequirements() {
            const requirements = container.querySelectorAll(".requirement");

            requirements.forEach((req, index) => {
                const label = req.querySelector(".requirement-label");
                label.textContent = `Requirement ${index + 1}`;
            });
        }

        function noValuesEmpty(valuesArray) {
            for (const value of valuesArray) {
                if (value.trim() !== '') return false;
            }
            return true;
        }

        async function populateRequirement(initialValue) {
            for (const requirement of initialValue) {
                addNewRequirement();
                const requirementContainer = container.querySelector(`#requirement_${numRequirements}`);

                const category = requirementContainer.querySelector(".category");
                category.value = requirement.category;
                category.dispatchEvent(new Event("change"));

                const filter = requirementContainer.querySelector(".filter");
                filter.value = requirement.filter.field;
                filter.dispatchEvent(new Event("change"));

                const condition = requirementContainer.querySelector(".condition");
                condition.value = requirement.filter.condition.keyword;
                condition.addEventListener("condition-ready", () => {
                    const values = requirementContainer.querySelectorAll(".value");
                    values.forEach((field, index) => {
                    field.value = requirement.filter.condition.values[index];
                    });
                });
                condition.dispatchEvent(new Event("change"));
            }
        }

        function buildAndAttachRequirementsJSON(event) {
            const requirements = container.querySelectorAll(".requirement");
            const ast = [];

            requirements.forEach(req => {
                const category = req.querySelector(".category")?.value;
                const filter   = req.querySelector(".filter")?.value;
                const condition = req.querySelector(".condition")?.value;
                const valueList = req.querySelectorAll(".value");
                const values = [...valueList].map(node => node.value);

                if (!category || !filter || !condition || noValuesEmpty(values)) {
                    return; // skip
                }

                const categoryInfo = config.categories[category];
                const categoryModel = categoryInfo.model;
                const studentField = categoryInfo.student_field;

                
                const filterInfo = categoryInfo.filters[filter];
                const sum = [...filterInfo.sum];
                const count = [...filterInfo.count];
                const orderBy = [...filterInfo.order_by];

                const conditionInfo = filterInfo.conditions[condition];
                const conditionType = conditionInfo.type;

                ast.push(
                    {
                        "category": category,
                        "model": categoryModel,
                        "student_field": studentField,
                        "sum": sum,
                        "count": count,
                        "order_by": orderBy,
                        "filter": {
                            "field": filter,
                            "condition": {
                                "type": conditionType,
                                "keyword": condition,
                                "values": values,
                            }
                        }
                    }
                );
                
            });

            input.value = JSON.stringify(ast);
        }
    }


};