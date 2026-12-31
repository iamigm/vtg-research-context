    def policy(self,initial_answer,prompt=None):
        p=self.plan
        max_tick=10*p["end_units"]//p["units_per_second"]
        width=len(str(max_tick))
        request=(prompt or POLICY_TEMPLATE).format(duration=p["D"],query=self.sample["query"],
                 answer=initial_answer,K=p["K"],minimum="0"*width,maximum=max_tick,width=width)
        content=[dict(type="video",video=self.sample["video_path"]),dict(type="text",text=request)]
        text=self.processor.apply_chat_template([dict(role="user",content=content)],tokenize=False,
                                                 add_generation_prompt=True)
        # The prefix is the exact initial video. Reuse its pixels and time labels.
        initial,base=self.initial()
        cpu,meta=self._build(p["conditions"]["B"],text,base,initial["pixel_values_videos"])
        _check(meta["time_strings"]==base["time_strings"] and meta["vision_start_positions"]==base["vision_start_positions"],
               "policy changed video prefix")
        meta.update(condition="request",request_prompt=request,K=p["K"],max_tick=max_tick,width=width)
        return cpu,meta
