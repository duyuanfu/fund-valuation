package com.fund.valuation.web;

import com.fund.valuation.config.JwtAuthFilter;
import com.fund.valuation.dto.NotificationChannelView;
import com.fund.valuation.service.UserNotificationChannelService;
import jakarta.servlet.http.HttpServletRequest;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.Map;

@RestController
@RequestMapping("/api/user/notification-channel")
@RequiredArgsConstructor
public class NotificationChannelController {

    private final UserNotificationChannelService channelService;
    private final com.fund.valuation.scheduler.DailyReminderScheduler dailyReminderScheduler;

    @GetMapping
    public ResponseEntity<NotificationChannelView> getChannel(HttpServletRequest request) {
        String username = currentUser(request);
        return ResponseEntity.ok(channelService.getChannel(username));
    }

    @PostMapping
    public ResponseEntity<?> updateChannel(HttpServletRequest request,
                                           @RequestBody NotificationChannelView req) {
        String username = currentUser(request);
        try {
            return ResponseEntity.ok(channelService.updateChannel(username, req));
        } catch (IllegalArgumentException e) {
            return ResponseEntity.badRequest().body(Map.of("error", e.getMessage()));
        }
    }

    @PostMapping("/bind-email")
    public ResponseEntity<?> bindEmail(HttpServletRequest request,
                                       @RequestBody Map<String, String> body) {
        String username = currentUser(request);
        String email = body != null ? body.get("email") : null;
        if (email == null || email.isBlank()) {
            return ResponseEntity.badRequest().body(Map.of("error", "邮箱地址不能为空"));
        }
        try {
            channelService.bindEmail(username, email);
            return ResponseEntity.ok(Map.of("success", true, "message", "邮箱绑定成功，盘中提醒已开启！"));
        } catch (IllegalArgumentException e) {
            return ResponseEntity.badRequest().body(Map.of("error", e.getMessage()));
        }
    }

    @PostMapping("/test-email")
    public ResponseEntity<?> testEmail(HttpServletRequest request,
                                       @RequestBody(required = false) Map<String, String> body) {
        String username = currentUser(request);
        String email = body != null ? body.get("email") : null;
        try {
            channelService.testEmail(username, email);
            return ResponseEntity.ok(Map.of("success", true, "message", "测试邮件已成功发送，请注意查收收件箱或垃圾箱！"));
        } catch (IllegalArgumentException e) {
            return ResponseEntity.badRequest().body(Map.of("error", e.getMessage()));
        } catch (Exception e) {
            return ResponseEntity.status(500).body(Map.of("error", e.getMessage() != null ? e.getMessage() : "邮件发送异常"));
        }
    }

    @PostMapping("/test-serverchan")
    public ResponseEntity<?> testServerchan(HttpServletRequest request,
                                            @RequestBody(required = false) Map<String, String> body) {
        String username = currentUser(request);
        String serverchanKey = body != null ? body.get("serverchanKey") : null;
        try {
            channelService.testServerchan(username, serverchanKey);
            return ResponseEntity.ok(Map.of("success", true, "message", "Server酱微信测试消息已成功发出，请在微信中查收！"));
        } catch (IllegalArgumentException e) {
            return ResponseEntity.badRequest().body(Map.of("error", e.getMessage()));
        } catch (Exception e) {
            return ResponseEntity.status(500).body(Map.of("error", e.getMessage() != null ? e.getMessage() : "Server酱微信推送异常"));
        }
    }

    @PostMapping("/test-wechat")
    public ResponseEntity<?> testWechat(HttpServletRequest request,
                                        @RequestBody(required = false) Map<String, String> body) {
        String username = currentUser(request);
        String tokenOrUrl = body != null ? body.get("wechatTarget") : null;
        String channelType = body != null ? body.get("wechatChannelType") : null;
        try {
            channelService.testWechat(username, tokenOrUrl, channelType);
            return ResponseEntity.ok(Map.of("success", true, "message", "微信推送测试已成功发出，请查收！"));
        } catch (IllegalArgumentException e) {
            return ResponseEntity.badRequest().body(Map.of("error", e.getMessage()));
        } catch (Exception e) {
            return ResponseEntity.status(500).body(Map.of("error", e.getMessage() != null ? e.getMessage() : "微信推送异常"));
        }
    }

    @PostMapping("/test-daily-reminder")
    public ResponseEntity<?> testDailyReminder(HttpServletRequest request,
                                               @org.springframework.web.bind.annotation.RequestParam(defaultValue = "intraday") String type) {
        String username = currentUser(request);
        boolean isEvening = "evening".equalsIgnoreCase(type);
        try {
            Map<String, Object> result = dailyReminderScheduler.executeUserReminderDirectly(username, isEvening);
            return ResponseEntity.ok(result);
        } catch (IllegalArgumentException e) {
            return ResponseEntity.badRequest().body(Map.of("error", e.getMessage()));
        } catch (Exception e) {
            return ResponseEntity.status(500).body(Map.of("error", e.getMessage() != null ? e.getMessage() : "即时日报测试发送异常"));
        }
    }

    private String currentUser(HttpServletRequest request) {
        String username = (String) request.getAttribute(JwtAuthFilter.ATTR_USERNAME);
        if (username == null) {
            throw new SecurityException("请先登录账号");
        }
        return username;
    }
}
