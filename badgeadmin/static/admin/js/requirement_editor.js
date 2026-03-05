window.RequirementEditor = {
    init(container, config, initialValue, inputName) {
        initialValue = JSON.parse(initialValue);
        container.innerHTML = `
            <div>
                <button id="id_badge_requirement" type="button">Add requirement</button>
            </div>
        `;

        const addRequirement = container.querySelector("#id_badge_requirement");
        let numRequirements = 0;
        let numCategories = 0;
        let numFilters = 0;
        let numConditions = 0;
        let numValueContainers = 0;
        let numValues = 0;

        async function changeCondition(event) {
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
                // For hver verdi i values til condition
                // Ønsker jeg å lage et felt (enten input eller select) for verdien
                values.innerHTML = "";
                for (const [key, value] of Object.entries(config.categories[category.value].filters[filter.value].conditions[condition.value].values)) {
                    numValues++
                    if (value.type == "select") {
                        values.innerHTML += `<select id="value_${numValues}" class="value"><option value select>---</option></select>`
                        // Lag select felt med value.model som alternativer
                        const res = await fetch(`/gamification/get_model_objects/${value.model}`);
                        const data = await res.json();

                        value_select = values.querySelector(".value");
                        data.results.forEach(obj => {
                            value_select.innerHTML += `<option value=${obj.id}>${obj.display_name}</option>`;
                        });
                        
                    }
                    else {
                        // Lag inputfelt med value.type som type
                        values.innerHTML += `<input type="${value.type}" id="value_${numValues}" class="value"></input>`
                    }

                }
            }
        }

        function changeFilter(event) {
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
                condition.addEventListener("change", changeCondition);
            } else {
                if (condition) {
                    condition.parentNode.remove();
                }
            }
        }

        function changeCategory(event) {
            const category = event.target;
            const categoryContainer = category.parentNode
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
                }
                filter.innerHTML = "<option value selected>---</option>";
                for (const [key, value] of Object.entries(config.categories[category.value].filters)) {
                    filter.innerHTML += `<option value=${key}>${value.display_name}</option>`;
                }
                filter.addEventListener("change", changeFilter);
            } else {
                if (filter) {
                    categoryContainer.parentNode.remove();
                    renumberRequirements();
                }
            }
        };

        function renumberRequirements() {
            const requirements = container.querySelectorAll(".requirement");

            requirements.forEach((req, index) => {
                const label = req.querySelector(".requirement-label");
                label.textContent = `Requirement ${index + 1}`;
            });
        }

        function addNewRequirement(event) {
            numRequirements++;
            numCategories++;
            addRequirement.insertAdjacentHTML("beforebegin", 
                `
                <div id=requirement_${numRequirements} class="requirement">
                    <span class="requirement-label"></span>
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

            category.addEventListener("change", changeCategory);
            renumberRequirements();
        };

        addRequirement.addEventListener("click", addNewRequirement);
    }

    
};