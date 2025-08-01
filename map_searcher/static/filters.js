document.addEventListener('DOMContentLoaded', () => {

  // --- ЕДИНЫЙ КОНФИГУРАЦИОННЫЙ МАССИВ ДЛЯ ВСЕХ ФИЛЬТРОВ ---
  const slidersConfig = [
    { minId: 'minDifficulty', maxId: 'maxDifficulty', valMinId: 'minDifficultyVal', valMaxId: 'maxDifficultyVal', barId: 'difficultyBar', dataKey: 'difficulty' },
    { minId: 'minLength', maxId: 'maxLength', valMinId: 'minLengthVal', valMaxId: 'maxLengthVal', barId: 'lengthBar', dataKey: 'length' },
    { minId: 'minBPM', maxId: 'maxBPM', valMinId: 'minBPMVal', valMaxId: 'maxBPMVal', barId: 'bpmBar', dataKey: 'bpm' },
    { minId: 'minAR', maxId: 'maxAR', valMinId: 'minARVal', valMaxId: 'maxARVal', barId: 'arBar', dataKey: 'ar' },
    { minId: 'minCS', maxId: 'maxCS', valMinId: 'minCSVal', valMaxId: 'maxCSVal', barId: 'csBar', dataKey: 'cs' },
    { minId: 'minOD', maxId: 'maxOD', valMinId: 'minODVal', valMaxId: 'maxODVal', barId: 'odBar', dataKey: 'od' },
    { minId: 'minHP', maxId: 'maxHP', valMinId: 'minHPVal', valMaxId: 'maxHPVal', barId: 'hpBar', dataKey: 'hp' },
  ];

  // --- ЧАСТЬ 1: ИСПРАВЛЕННАЯ ЛОГИКА УПРАВЛЕНИЯ СЛАЙДЕРАМИ ---
  slidersConfig.forEach(config => {
    const minSlider = document.getElementById(config.minId);
    const maxSlider = document.getElementById(config.maxId);
    const valMin = document.getElementById(config.valMinId);
    const valMax = document.getElementById(config.valMaxId);
    const bar = document.getElementById(config.barId);

    if (!minSlider || !maxSlider) return;

    function updateSliderView() {
      // ИСПРАВЛЕНО: Используем parseFloat для корректного сравнения дробных чисел
      if (parseFloat(minSlider.value) > parseFloat(maxSlider.value)) {
        // Чтобы ползунки не перескакивали, просто синхронизируем их при пересечении
        maxSlider.value = minSlider.value;
      }

      // ИСПРАВЛЕНО: Читаем значения как float
      const minVal = parseFloat(minSlider.value);
      const maxVal = parseFloat(maxSlider.value);
      const step = parseFloat(minSlider.step);

      // Обновляем текстовые метки
      valMin.textContent = minVal.toFixed(step < 1 ? 1 : 0);
      valMax.textContent = maxVal.toFixed(step < 1 ? 1 : 0);
      
      // Вычисляем и устанавливаем позицию и ширину цветной полосы
      const minPercent = ((minVal - minSlider.min) / (minSlider.max - minSlider.min)) * 100;
      const maxPercent = ((maxVal - minSlider.min) / (minSlider.max - minSlider.min)) * 100;

      bar.style.left = `${minPercent}%`;
      bar.style.width = `${maxPercent - minPercent}%`;
    }

    // Эта функция обеспечивает, что минимальное значение никогда не превысит максимальное
    function enforceMinMax() {
        if (parseFloat(minSlider.value) > parseFloat(maxSlider.value)) {
            minSlider.value = maxSlider.value;
        }
    }

    minSlider.addEventListener('input', updateSliderView);
    maxSlider.addEventListener('input', updateSliderView);
    
    // Дополнительно проверяем на 'change', чтобы гарантировать корректность после отпускания мыши
    minSlider.addEventListener('change', enforceMinMax);
    maxSlider.addEventListener('change', enforceMinMax);

    updateSliderView(); // Инициализация при загрузке
  });


  // --- ЧАСТЬ 2: ЛОГИКА ФИЛЬТРАЦИИ И ПЕРЕКЛЮЧЕНИЯ (она уже была корректной) ---
  const applyBtn = document.getElementById('applyFilters');
  const mapsContainer = document.getElementById('mapsContainer');
  const toggleFiltersBtn = document.getElementById('toggleFilters');
  const filtersPanel = document.getElementById('filtersPanel');

  if (applyBtn) {
    applyBtn.addEventListener('click', () => {
      const cards = mapsContainer.querySelectorAll('.card');
      const filterValues = {};

      slidersConfig.forEach(({ dataKey, minId, maxId }) => {
        filterValues[dataKey] = {
          min: parseFloat(document.getElementById(minId).value),
          max: parseFloat(document.getElementById(maxId).value),
        };
      });

      cards.forEach(card => {
        let isVisible = true;
        for (const { dataKey } of slidersConfig) {
          const cardValue = parseFloat(card.dataset[dataKey]);
          if (isNaN(cardValue)) continue;
          if (cardValue < filterValues[dataKey].min || cardValue > filterValues[dataKey].max) {
            isVisible = false;
            break;
          }
        }
        card.style.display = isVisible ? '' : 'none';
      });
    });
  }

  if (toggleFiltersBtn) {
    toggleFiltersBtn.addEventListener('click', () => {
      const isVisible = filtersPanel.style.display === 'block';
      filtersPanel.style.display = isVisible ? 'none' : 'block';
      toggleFiltersBtn.textContent = isVisible ? 'Показать фильтры' : 'Скрыть фильтры';
    });
  }
});