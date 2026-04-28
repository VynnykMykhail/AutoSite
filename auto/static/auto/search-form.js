document.addEventListener('DOMContentLoaded', () => {


        const urlParams = new URLSearchParams(window.location.search);
        const id = urlParams.get('type');
        const brand=urlParams.get('brand');
        const year=urlParams.get('year');
        const price=urlParams.get('price');
        const regions=urlParams.get('region')
        const fuel=urlParams.get('fuel')
        const gear=urlParams.get('gear')
        if(id&&id!=1){
            select1=document.querySelector(".s1")
            select1.querySelector(".search-filter-check").checked=false
            select1.querySelector(".search-filter").classList.remove("selected")

            select=document.querySelector(`.s${id}`)
            select.querySelector(".search-filter-check").checked=true
            select.querySelector(".search-filter").classList.add("selected")
        }
        document.querySelectorAll('.select-button').forEach(b=>{
            const selected=b.querySelector('.selection-selected')
            const box=b.querySelector(".select-box")
            if(box.classList.contains("brand")){
                if(brand){
                    box.querySelectorAll(".option").forEach(op=>{
                        if(op.getAttribute("data-value")==brand){
                            op.classList.add('checked')
                            selected.innerText=op.querySelector(".select-text").innerText
                            selected.setAttribute("data-value",brand)
                        }
                    })
                }
            }
            else if(box.classList.contains("year")){
                if(year){
                    const yearArray=year.split(',')
                    if(yearArray.length>1){
                        selected.innerText="От "+yearArray[0].slice(0)+" до "+yearArray[1].slice(0)
                        box.querySelector(".from").querySelector(`.from${yearArray[0].slice(0)}`).classList.add("checked")
                        box.querySelector(".to").querySelector(`.to${yearArray[1].slice(0)}`).classList.add("checked")
                        selected.setAttribute("data-value",yearArray.join(','))
                    }
                    else{
                        if(yearArray[0].includes("f")){
                            selected.innerText="От "+yearArray[0].slice(1)
                            box.querySelector(".from").querySelector(`.from${yearArray[0].slice(1)}`).classList.add("checked")
                            selected.setAttribute("data-value",yearArray[0])
                        }
                        else{
                            selected.innerText="До "+yearArray[0].slice(1)
                            box.querySelector(".to").querySelector(`.to${yearArray[0].slice(1)}`).classList.add("checked")
                            selected.setAttribute("data-value",yearArray[0])
                        }
                    }
                }
            }
            else if(box.classList.contains("price")){
                if(price){
                    const priceArray=price.split(',')
                    if(priceArray.length>1){
                        selected.innerText="От "+priceArray[0]+" до "+priceArray[1]
                        box.querySelector(".from").value=priceArray[0]
                        box.querySelector(".to").value=priceArray[1]
                        selected.setAttribute("data-value",priceArray.join(','))
                    }
                    else{
                        if(priceArray[0].includes("f")){
                            selected.innerText="От "+priceArray[0].slice(1)
                            box.querySelector(".from").value=priceArray[0].slice(1)
                            selected.setAttribute("data-value",priceArray[0])
                        }
                        else{
                            selected.innerText="До "+priceArray[0].slice(1)
                            box.querySelector(".to").value=priceArray[0].slice(1)
                            selected.setAttribute("data-value",priceArray[0])
                        }
                    }
                }
            }
            else if(box.classList.contains("multi")){
                if(box.classList.contains("region")){
                    if(regions){
                        const region=regions.split(',')
                        box.querySelectorAll(".option").forEach(op=>{
                            if(region.includes(op.getAttribute('data-value'))){
                                op.classList.add("checked")
                                selected.innerText+=regions
                                selected.setAttribute("data-value", selected.getAttribute("data-value")+op.getAttribute("data-value")+',')
                            }
                        })
                        selected.innerText=selected.innerText.slice(0, -1); 
                        selected.setAttribute("data-value", selected.getAttribute("data-value").slice(0,-1))
                    }
                }
                else if(box.classList.contains("fuel")){
                    if(fuel){
                        const fuels=fuel.split(',')
                        box.querySelectorAll(".option").forEach(op=>{
                            if(fuels.includes(op.getAttribute('data-value'))){
                                op.classList.add("checked")
                                selected.innerText+=op.querySelector(".select-text").innerText+","
                                selected.setAttribute("data-value", selected.getAttribute("data-value")+op.getAttribute("data-value")+',')
                            }
                        })
                        selected.innerText=selected.innerText.slice(0, -1); 
                        selected.setAttribute("data-value", selected.getAttribute("data-value").slice(0,-1))
                    }
                }
                else if(box.classList.contains("gear")){
                    if(gear){
                        const gears=gear.split(',')
                        box.querySelectorAll(".option").forEach(op=>{
                            if(gears.includes(op.getAttribute('data-value'))){
                                op.classList.add("checked")
                                selected.innerText+=op.querySelector(".select-text").innerText+","
                                selected.setAttribute("data-value", selected.getAttribute("data-value")+op.getAttribute("data-value")+',')
                            }
                        })
                        selected.innerText=selected.innerText.slice(0, -1); 
                        selected.setAttribute("data-value", selected.getAttribute("data-value").slice(0,-1))
                    }
                }
                
            }
        })

        document.querySelectorAll('.select-button').forEach(b => {
            b.addEventListener('click', (event)=> {
                event.stopPropagation();
                event.preventDefault();
                const target=b.querySelector(`.select-box`);
                if(target.classList.contains('hidden')){
                    document.querySelectorAll(".select-box").forEach(active=>{
                        active.classList.remove('active')
                        active.classList.add('hidden')
                    })
                    target.classList.remove('hidden');
                    target.classList.add('active');
                }
                else{
                   target.classList.remove('active');
                    target.classList.add('hidden');
                }
                const arrow=b.querySelector('.arrow');
                arrow.classList.toggle('active')
            })
            b.querySelectorAll(`.select-box`).forEach(target=>{
                if(target.classList.contains("price")){
                    let selectedInfo=b.querySelector('.selection-selected')
                    target.querySelectorAll(".price-input").forEach(input=>{
                        input.addEventListener("click",(event=>{
                            event.stopPropagation();
                        }))
                        input.addEventListener("change", (event)=>{
                            const from=target.querySelector(".from")
                            const to=target.querySelector(".to")
                            if(from.value>to.value&to.value!=""){
                                const oldFrom=from.value
                                from.value=to.value
                                to.value=oldFrom
                            }
                            if(from.value!=""&to.value!=""){
                                selectedInfo.textContent="От "+from.value+" до "+to.value
                                selectedInfo.setAttribute('data-value',`${from.value},${to.value}`)
                            }
                            else if(from.value!=""){
                                selectedInfo.textContent="От "+from.value
                                selectedInfo.setAttribute('data-value',`f${from.value}`)
                            }
                            else if(to.value!=""){
                                selectedInfo.textContent="До "+to.value
                                selectedInfo.setAttribute('data-value',`t${to.value}`)
                            }
                            else{
                                selectedInfo.textContent=""
                                selectedInfo.setAttribute('data-value',``)
                            }
                        })
                    })
                }
                else{
                    let selectedInfo=b.querySelector('.selection-selected')
                    target.querySelectorAll('.option').forEach(option=>{
                        if (target.classList.contains("year")){
                            option.addEventListener('click', (event)=>{
                                event.stopPropagation();
                                event.preventDefault();
                                
                                selectedInfo.textContent=""
                                selectedInfo.setAttribute('data-value',"")
                                if(option.classList.contains('checked')){
                                    option.classList.remove('checked')
                                }
                                else{
                                    let old=option.parentElement.querySelector('.checked')
                                    if (old){old.classList.remove('checked')}
                                    
                                    option.classList.add('checked')
                                }
                                const from=target.querySelector(".from").querySelector(".checked")
                                const to=target.querySelector(".to").querySelector(".checked")
                                if(to&&from){
                                    if(parseInt(from.getAttribute("data-value"))>parseInt(to.getAttribute("data-value"))){
                                        const newFrom=target.querySelector(".from").querySelector(`.from${to.getAttribute("data-value")}`)
                                        const newTo=target.querySelector(".to").querySelector(`.to${from.getAttribute("data-value")}`)
                                        to.classList.remove("checked")
                                        newTo.classList.add("checked")
                                        from.classList.remove("checked")
                                        newFrom.classList.add("checked")
                                        selectedInfo.textContent="От "+newFrom.getAttribute("data-value")+" до "+newTo.getAttribute("data-value")
                                        selectedInfo.setAttribute('data-value',`${newFrom.getAttribute("data-value")},${newTo.getAttribute("data-value")}`)
                                    }
                                    else{
                                        selectedInfo.textContent="От "+from.getAttribute("data-value")+" до "+to.getAttribute("data-value")
                                        selectedInfo.setAttribute('data-value',`${from.getAttribute("data-value")},${to.getAttribute("data-value")}`)
                                    }
                                }
                                else if(to||from){
                                    if(to){
                                        selectedInfo.textContent="До "+to.getAttribute("data-value")
                                        selectedInfo.setAttribute('data-value',`t${to.getAttribute("data-value")}`)
                                    }
                                    else{
                                        selectedInfo.textContent="От "+from.getAttribute("data-value")
                                        selectedInfo.setAttribute('data-value',`f${from.getAttribute("data-value")}`)
                                    }
                                }
                            })
                        }
                        else{
                            option.addEventListener('click', (event)=> {
                                event.stopPropagation();
                                event.preventDefault();
                                selectedInfo.textContent=""
                                selectedInfo.setAttribute('data-value',"")
                                
                                if(option.parentElement.classList.contains("multi")){
                                    if(option.classList.contains('checked')){
                                        option.classList.remove('checked')
                                    }
                                    else{
                                        option.classList.add('checked')
                                    }
                                    
                                    let checked=b.querySelectorAll('.checked')
                                    let values=""
                                    checked.forEach(div=>{
                                        selectedInfo.textContent+=div.querySelector(".select-text").textContent+","
                                        values+=div.getAttribute('data-value')+","
                                    });
                                    selectedInfo.setAttribute('data-value',values)
                                    selectedInfo.innerText=selectedInfo.innerText.slice(0, -1); 
                                    selectedInfo.setAttribute("data-value", selectedInfo.getAttribute("data-value").slice(0,-1))
                                }
                                else{
                                    if(option.classList.contains('checked')){
                                        option.classList.remove('checked')
                                    }
                                    else{
                                        let old=option.parentElement.querySelector('.checked')
                                        if (old){old.classList.remove('checked')}
                                        
                                        option.classList.add('checked')
                                    }
                                    let checked=b.querySelectorAll('.checked')
                                    checked.forEach(div=>{
                                        selectedInfo.textContent+=div.querySelector(".select-text").textContent
                                        selectedInfo.setAttribute('data-value',div.getAttribute('data-value'))
                                    });
                                }
                            });
                        }
                
                    })
                }
                    
            });

        });
        document.querySelectorAll(".search-filter").forEach(select=>{
            select.addEventListener("click", (event)=>{
                event.stopPropagation();
                event.preventDefault();
                document.querySelectorAll(".search-filter").forEach(s=>{
                    s.classList.remove("selected")
                    s.parentElement.querySelector(".search-filter-check").checked = false
                })
                select.classList.toggle("selected")
                select.parentElement.querySelector(".search-filter-check").checked=true
            })
        })

        const form=document.querySelector(".search-form")
        form.addEventListener("submit", function(e){
            event.preventDefault();
            const formData = new FormData();
            formData.append("type",document.querySelector(".search-filter.selected").parentElement.querySelector(".search-filter-check").value)
            document.querySelectorAll(".selection-selected").forEach(info=>{
                if(info.getAttribute('data-value')&&info.getAttribute("data-value")!=""){
                    formData.append(info.getAttribute('data-type'),info.getAttribute("data-value"))
                }
            })
            const params = new URLSearchParams(formData);
            console.log(params.toString())
            window.location.href = "/auto/searchResults/?"+ params.toString()
        })
})