package com.fund.valuation.service;

import org.springframework.stereotype.Component;

import java.util.LinkedHashMap;
import java.util.Map;

/**
 * 指数基金 -> 跟踪指数(secid)的解析。
 * 优先精确代码映射,其次按名称关键词推断。
 */
@Component
public class TrackIndexResolver {

    private static final Map<String, String> CODE_TARGET_MAP = new LinkedHashMap<>();
    private static final Map<String, String> KEYWORD_INDEX = new LinkedHashMap<>();

    static {
        // 明确的联接基金代码 -> 标的指数映射 (以底层公允指数优先，避免场内ETF遭遇10%涨跌停板焊死导致严重失真)
        CODE_TARGET_MAP.put("020465", "2.931865"); // 招商中证半导体产业ETF发起式联接C -> 标的中证半导指数 (公允价值，解决11.27场内ETF卡在10%而实际暴涨16.49%问题)
        CODE_TARGET_MAP.put("008888", "0.980017"); // 华夏国证半导体芯片ETF联接C -> 标的国证芯片指数
        CODE_TARGET_MAP.put("025857", "0.159326"); // 华夏中证电网设备主题ETF发起式联接C -> 标的电网设备指数
        CODE_TARGET_MAP.put("561980", "2.931865"); // 561980 半导体设备ETF招商 -> 标的中证半导指数

        // 名称关键词 -> 指数 secid(与行情接口对齐)
        KEYWORD_INDEX.put("沪深300", "1.000300");
        KEYWORD_INDEX.put("中证800", "1.000906");
        KEYWORD_INDEX.put("中证1000", "1.000852");
        KEYWORD_INDEX.put("中证500", "1.000905");
        KEYWORD_INDEX.put("中证2000", "2.932000");
        KEYWORD_INDEX.put("上证50", "1.000016");
        KEYWORD_INDEX.put("上证180", "1.000010");
        KEYWORD_INDEX.put("科创50", "1.000688");
        KEYWORD_INDEX.put("科创100", "1.000698");
        KEYWORD_INDEX.put("红利低波", "2.931446");
        KEYWORD_INDEX.put("中证红利", "1.000922");
        KEYWORD_INDEX.put("红利", "1.000922");
        KEYWORD_INDEX.put("上证指数", "1.000001");
        KEYWORD_INDEX.put("深证100", "0.399330");
        KEYWORD_INDEX.put("深证成指", "0.399001");
        KEYWORD_INDEX.put("创业板", "0.399006");
        KEYWORD_INDEX.put("中证100", "1.000903");
        KEYWORD_INDEX.put("国证2000", "0.399303");
        KEYWORD_INDEX.put("央企", "1.000926");
        KEYWORD_INDEX.put("白酒", "0.399997");
        KEYWORD_INDEX.put("酒", "0.399987");
        KEYWORD_INDEX.put("食品饮料", "1.000807");
        KEYWORD_INDEX.put("医药", "1.000933");
        KEYWORD_INDEX.put("消费", "1.000932");
        KEYWORD_INDEX.put("银行", "0.399986");
        KEYWORD_INDEX.put("证券", "0.399975");
        KEYWORD_INDEX.put("券商", "0.399975");
        KEYWORD_INDEX.put("中证半导体产业", "2.931865");
        KEYWORD_INDEX.put("半导体产业", "2.931865");
        KEYWORD_INDEX.put("国证芯片", "0.980017");
        KEYWORD_INDEX.put("芯片", "0.980017");
        KEYWORD_INDEX.put("半导体", "2.931865");
        KEYWORD_INDEX.put("光伏", "2.931151");
        KEYWORD_INDEX.put("电网设备", "0.159326");
        KEYWORD_INDEX.put("电网", "0.159326");
        KEYWORD_INDEX.put("新能源", "1.000941");
        KEYWORD_INDEX.put("储能电池", "0.159566");
        KEYWORD_INDEX.put("储能", "0.159566");
        KEYWORD_INDEX.put("新能源车", "2.930997");
        KEYWORD_INDEX.put("新能车", "2.930997");
        KEYWORD_INDEX.put("电池", "0.159755");
        KEYWORD_INDEX.put("创新药", "0.159992");
        KEYWORD_INDEX.put("医疗", "1.512170");
        KEYWORD_INDEX.put("煤炭", "0.399998");
        KEYWORD_INDEX.put("传媒", "0.399971");
        KEYWORD_INDEX.put("通信", "1.000936");
        KEYWORD_INDEX.put("软件", "2.930601");
        KEYWORD_INDEX.put("计算机", "1.000935");
        KEYWORD_INDEX.put("黄金股", "0.159562");
        KEYWORD_INDEX.put("黄金产业", "0.159562");
        KEYWORD_INDEX.put("黄金", "1.518880");
        KEYWORD_INDEX.put("人工智能", "0.159819");
        KEYWORD_INDEX.put("AI", "0.159819");
        KEYWORD_INDEX.put("纳斯达克", "1.513100");
        KEYWORD_INDEX.put("恒生科技", "1.513180");
        KEYWORD_INDEX.put("游戏", "0.159869");
        KEYWORD_INDEX.put("军工", "1.512660");
        KEYWORD_INDEX.put("国防", "1.512660");
        KEYWORD_INDEX.put("有色", "1.512400");
        KEYWORD_INDEX.put("畜牧养殖", "0.159865");
        KEYWORD_INDEX.put("畜牧", "0.159865");
        KEYWORD_INDEX.put("养殖", "0.159865");
    }

    /**
     * 解析跟踪指数 secid,无法识别返回 null。
     */
    public String resolve(String fundCode, String fundName) {
        if (fundCode != null && CODE_TARGET_MAP.containsKey(fundCode)) {
            return CODE_TARGET_MAP.get(fundCode);
        }
        if (fundName == null || fundName.isBlank()) {
            return null;
        }
        for (var e : KEYWORD_INDEX.entrySet()) {
            if (fundName.contains(e.getKey())) {
                return e.getValue();
            }
        }
        return null;
    }
}
