window.RequirementEditor = {
    init(container, config, initialValue, inputName) {
        initialValue = JSON.parse(initialValue);
        container.innerHTML = `
            <div>
                <button id="addRequirement" type="button">Add requirement</button>
            </div>
        `;

        const addRequirement = container.querySelector("#addRequirement");
        let numRequirements = 0;

        function changeFilter(event) {
            const filter = event.target;
            const filterConatiner = filter.parentNode;
            let condition = filterConatiner.parentNode.querySelector("#condition")

            event.target.insertAdjacentHTML("afterend",
                ``
            );
        }

        function changeCategory(event) {
            const category = event.target;
            const categoryContainer = category.parentNode
            let filter = categoryContainer.parentNode.querySelector("#filter");

            if (category.value) {
                if (!filter) {
                    categoryContainer.insertAdjacentHTML("afterend", 
                        `
                        <div id=filter_container>
                        <label for="filter">Select filter:</label>
                        <select id="filter"></select>
                        </div>
                        `
                    );
                    filter = categoryContainer.parentNode.querySelector("#filter");
                }
                filter.innerHTML = "<option value selected>---</option>";
                for (const [key, value] of Object.entries(config.categories[category.value].filters)) {
                    filter.innerHTML += `<option value=${key}>${value.display_name}</option>`;
                }
                filter.addEventListener("change", changeFilter);
            } else {
                if (filter) {
                    filter.parentNode.remove();
                }
            }
        };

        function addNewRequirement(event) {
            numRequirements += 1;
            addRequirement.insertAdjacentHTML("beforebegin", 
                `
                <div id=requirement_${numRequirements} class="requirement">
                    <b>Requirement ${numRequirements}</b>
                    <div id=category_container>
                        <label for="category">Select category:</label>
                        <select id="category">
                            <option value selected>---</option>
                        </select>
                    </div>
                </div>
                `
            );
            const requirement = container.querySelector(`#requirement_${numRequirements}`);
            const category = requirement.querySelector("#category");
            for (const [key, value] of Object.entries(config.categories)) {
                category.innerHTML += `<option value=${key}>${value.display_name}</option>`;
            }

            category.addEventListener("change", changeCategory);

        };

        addRequirement.addEventListener("click", addNewRequirement);
        // addRequirement.addEventListener("change", changeResponse);
    }
};