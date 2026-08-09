window.RequirementEditor = {
    init(container, config, inputName) {
        container.innerHTML = `
            <div id="id_badge_requirement">
                <button type="button" class="addbutton">Add requirement</button>
            </div id="id_badge_requirement">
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

        function removeRequirement(event) {
            requirementContainer = event.target.parentNode.parentNode;
            requirementContainer.remove();
            renumberRequirements();
        }

        function addNewRequirement(event) {
            numRequirements++;
            numCategories++;
            addRequirement.insertAdjacentHTML("beforebegin", 
                `
                <div id=requirement_${numRequirements} class="requirement">
                    <div class="requirement-header">
                        <span class="requirement-label"></span>
                        <button id=remove_requirement_${numRequirements} type="button" class="deletebutton" title="Remove requirement"></button>
                    </div>
                    <div class="requirement-row">
                        <label for="category_${numCategories}"><b>Select category:</b></label>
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

            const removeButton = container.querySelector(`#remove_requirement_${numRequirements}`);
            removeButton.addEventListener("click", removeRequirement);
        };

        function removeFilter(event) {
            filterContainer = event.target.parentNode.parentNode.parentNode;
            filterContainer.remove();
        }

        function categoryChanged(event) {
            const category = event.target;
            const categoryContainer = category.parentNode;
            let filterContainer = categoryContainer.parentNode.querySelector(".filter-container");
            
            if (category.value) {
                if (!filterContainer) {
                    numFilters++;
                    categoryContainer.insertAdjacentHTML("afterend", 
                        `
                        <div class="filter-container">
                            <div class="filter-scroller">
                                <div id="filter_${numFilters}"  class="filter-content">
                                    <div class="requirement-row">
                                        <div class="filter-label-container">
                                            <label for="filter_label_${numFilters}"><b>Select filter:</b></label>
                                        </div>
                                        <select id="filter_label_${numFilters}" class="filter_label"></select>
                                    </div>
                                </div>
                                <button class="add-filter addbutton" type="button">Add filter</button>
                            </div>
                        </div>
                        `
                    );
                    filterContainer = categoryContainer.parentNode.querySelector(".filter-container");

                    addFilterButton = filterContainer.querySelector(".add-filter");
                    addFilterButton.addEventListener("click", addAnotherFilter);
                }
                
                const filterLabels = filterContainer.querySelectorAll(".filter_label");
                filterLabels.forEach(filterLabel => {
                    filterLabel.innerHTML = "<option value selected>---</option>";
                    for (const [key, value] of Object.entries(config.categories[category.value].filters)) {
                       filterLabel.innerHTML += `<option value=${key}>${value.display_name}</option>`;
                    }
                    filterLabel.addEventListener("change", filterChanged);
                });
            } else {
                filterContainer.remove();
            }
        };

        function addAnotherFilter(event) {
            const requirement = event.target.parentNode.parentNode.parentNode;
            const category = requirement.querySelector(".category");
            const filterContainer = requirement.querySelector(".filter-container");
            const addFilterButton = filterContainer.querySelector(".add-filter");

            numFilters++;
            addFilterButton.insertAdjacentHTML("beforebegin", 
                `
                <div id="filter_${numFilters}" class="filter-content">
                    <div class="requirement-row">
                        <div class="filter-label-container">
                        <button id="remove_filter_${numFilters}" type="button" class="deletebutton delete-filter" title="Remove filter"></button>
                        <label for="filter_label_${numFilters}"><b>Select filter:</b></label>
                        </div>
                    <select id="filter_label_${numFilters}" class="filter_label"></select>
                    </div>
                </div>
                `
            );
            
            const filter = filterContainer.querySelector(`#filter_${numFilters}`);
            const filterLabel = filter.querySelector(".filter_label");
            filterLabel.innerHTML = "<option value selected>---</option>";
            for (const [key, value] of Object.entries(config.categories[category.value].filters)) {
                filterLabel.innerHTML += `<option value=${key}>${value.display_name}</option>`;
            }
            filterLabel.addEventListener("change", filterChanged);

            const removeButton = filterContainer.querySelector(`#remove_filter_${numFilters}`);
            removeButton.addEventListener("click", removeFilter);
        };

        function filterChanged(event) {
            const filterLabel = event.target;
            const filterContent = filterLabel.parentNode.parentNode;
            const category = filterContent.parentNode.parentNode.parentNode.querySelector(".category");
            
            let condition = filterContent.querySelector(".condition");
            if(filterLabel.value) {
                if (!condition) {
                    numConditions++;
                    filterContent.insertAdjacentHTML("beforeend",
                        `
                        <div class="requirement-row">
                        <label for="condition_${numConditions}"><b>Select condition:</b></label>
                        <select id="condition_${numConditions}" class="condition"></select>
                        </div>
                        `
                    );
                    condition = filterContent.querySelector(".condition");
                }
                condition.innerHTML = "<option value selected>---</option>";
                for (const [key, value] of Object.entries(config.categories[category.value].filters[filterLabel.value].conditions)) {
                    condition.innerHTML += `<option value=${key}>${value.display_name}</option>`
                }
                condition.addEventListener("change", conditionChanged);
            } else {
                const value = filterContent.querySelector(".values");
                value.parentNode.remove();
                condition.parentNode.remove();
            }
        }

        async function conditionChanged(event) {
            const condition = event.target;
            const filterContainer = condition.parentNode.parentNode;
            const category = filterContainer.parentNode.parentNode.parentNode.querySelector(".category");
            const filterLabel = filterContainer.querySelector(".filter_label");
            let values = filterContainer.querySelector(".values");

            if(condition.value) {
                if(!values) {
                    numValueContainers++;
                    filterContainer.insertAdjacentHTML("beforeend",
                        `
                        <div class="requirement-row">
                        <span class="values-label"><b>Select values:</b></span>
                        <div id="values_${numValueContainers}" class="values"></div>
                        </div>
                        `
                    )
                    values = filterContainer.querySelector(".values");
                }

                values.innerHTML = "";
                const conditionInfo = config.categories[category.value].filters[filterLabel.value].conditions[condition.value];
                const fields = conditionInfo.fields
                const type = conditionInfo.type
                for (let i = 0; i < fields; i++) {
                    numValues++
                    if (type == "object") {
                        values.innerHTML += `<select id="value_${numValues}" class="value"><option value selected>---</option></select>`
                        const res = await fetch(`/gamification/get_model_objects/${condition.value}`);
                        const data = await res.json();

                        value_select = values.querySelector(".value");
                        data.results.forEach(obj => {
                            value_select.innerHTML += `<option value=${obj.id}>${obj.display_name}</option>`;
                        });
                        
                    }
                    else {
                        values.innerHTML += `<input type="${type}" id="value_${numValues}" class="value"></input>`
                    }
                }
            } else {
                values.parentNode.remove();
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
                if (value.trim() == '') return false;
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

                const filters = requirement.filters
                filters.forEach((filter, index) => {
                    if (index > 0) {
                        addFilterButton = requirementContainer.querySelector(".add-filter");
                        addFilterButton.dispatchEvent(new Event("click"));
                    }

                    const filterLabel = requirementContainer.querySelector(`#filter_label_${numFilters}`);
                    filterLabel.value = filter.field;
                    filterLabel.dispatchEvent(new Event("change"));
                    const filterContent = filterLabel.parentNode.parentNode;
                
                    const condition = filterContent.querySelector(".condition");
                    condition.value = filter.condition.keyword;
                    
                    condition.addEventListener("condition-ready", () => {
                        const values = filterContent.querySelectorAll(".value");
                        values.forEach((field, index) => {
                        field.value = filter.condition.values[index];
                        });
                    }, {once: true});
                    condition.dispatchEvent(new Event("change"));
                });
            }
        }

        function buildAndAttachRequirementsJSON(event) {
            const requirements = container.querySelectorAll(".requirement");
            const ast = [];

            requirements.forEach(req => {
                const category = req.querySelector(".category")?.value;
                if (!category) {
                    return;
                }

                const categoryInfo = config.categories[category];
                const categoryModel = categoryInfo.model;
                const studentField = categoryInfo.student_field;
                
                const filters = req.querySelectorAll(".filter-content");

                allFilters = []
                allSums = []
                allCounts = []
                allOrderBys = []

                filters.forEach(filterContent => {
                    const filter = filterContent.querySelector(".filter_label")?.value;
                    const condition = filterContent.querySelector(".condition")?.value;
                    const valueList = filterContent.querySelectorAll(".value");
                    const values = [...valueList].map(node => node.value);
                    
                    if (!filter || !condition || !noValuesEmpty(values)) {
                        return; // TODO: give error message
                    }
                    
                    const filterInfo = categoryInfo.filters[filter];
                    const sum = [...filterInfo.sum];
                    const count = [...filterInfo.count];
                    const orderBy = [...filterInfo.order_by];

                    const conditionInfo = filterInfo.conditions[condition];
                    const conditionType = conditionInfo.type;

                    allFilters.push(
                        {
                            "field": filter,
                            "condition": {
                                "type": conditionType,
                                "keyword": condition,
                                "values": values,
                            }
                        }
                    )

                    if (sum.length != 0) {
                        allSums.push(...sum);
                    }
                    
                    if (count.length != 0) {
                        allCounts.push(...count);
                    }

                    if (orderBy.length != 0) {
                        allOrderBys.push(...orderBy);
                    }
                });

                if (allFilters.length === 0) {
                        return; // TODO: give error message
                    }

                ast.push(
                    {
                        "category": category,
                        "model": categoryModel,
                        "student_field": studentField,
                        "sum": allSums,
                        "count": allCounts,
                        "order_by": allOrderBys,
                        "filters": allFilters
                    }
                );
                
            });

            input.value = JSON.stringify(ast);
        }
    }

};