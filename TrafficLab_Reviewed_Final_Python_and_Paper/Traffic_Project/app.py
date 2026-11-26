        )
        fig.update_yaxes(showgrid=False)
        st.plotly_chart(fig, use_container_width=True)
        panel_close()

    with right:
        panel_open()
        st.subheader("Reading the result")
        st.markdown(f"**{winner}** is faster by **{diff:.2f} minutes** on average under the current settings.")
        st.markdown(
            "Because this is a stochastic model, the program does not output only one trip time. "
            "It generates a distribution of possible trip times using random intersection delays."
        )
        panel_close()

    panel_open()
    st.subheader("Travel-time summary")
    st.dataframe(results_df, use_container_width=True, hide_index=True)
    panel_close()

with tab2:
    a, b = st.columns([1.3, 0.7])
    with a:
        panel_open()
        st.subheader("Distribution of trip times")
        fig = px.histogram(
            trips_df,
            x="Total minutes",
            color="Route",
            nbins=48,
            opacity=0.7,
            barmode="overlay",
            color_discrete_map=COLORS,
            histnorm="probability density",
        )
        fig.update_layout(**PLOT, xaxis_title="Travel time (minutes)", yaxis_title="Probability density", height=430)
        st.plotly_chart(fig, use_container_width=True)
        panel_close()
    with b:
        panel_open()
        st.subheader("Quick checks")
        st.markdown("**5th to 95th percentile**")
        for route, s in results.items():
            st.write(f"{route}: {s['p05']:.2f} to {s['p95']:.2f} min")
        st.markdown("**Standard deviation**")
        for route, s in results.items():
            st.write(f"{route}: {s['sd']:.2f} min")
        st.markdown(
            '<div class="small-note">These ranges describe individual simulated trips, not confidence intervals for the mean.</div>',
            unsafe_allow_html=True,
        )
        panel_close()

with tab3:
    panel_open()
    st.subheader("Effect of changing the delay multiplier")
    st.markdown("Keep the route definitions fixed and vary only the scale applied to intersection delays.")
    fig = px.line(
        sens,
        x="Multiplier",
        y="Mean minutes",
        color="Route",
        markers=True,
        color_discrete_map=COLORS,
    )
    fig.update_layout(**PLOT, height=410, yaxis_title="Average travel time (minutes)", xaxis_title="Delay multiplier")
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(sens.pivot(index="Multiplier", columns="Route", values="Mean minutes"), use_container_width=True)
    st.markdown(
        '<div class="small-note">The same seed is used across multipliers for each route so the effect of the multiplier is easier to isolate.</div>',
        unsafe_allow_html=True,
    )
    panel_close()

with tab4:
    panel_open()
    st.subheader("Export project outputs")
    st.markdown("Download CSV files produced under the current settings.")
    d1, d2, d3 = st.columns(3)
    with d1:
        st.download_button(
            "Download route summary CSV",
            results_df.to_csv(index=False).encode("utf-8"),
            "route_summary.csv",
            "text/csv",
            use_container_width=True,
        )
    with d2:
        st.download_button(
            "Download simulated trips CSV",
            trips_df.to_csv(index=False).encode("utf-8"),
            "simulated_trips.csv",
            "text/csv",
            use_container_width=True,
        )
    with d3:
        st.download_button(
            "Download sensitivity results CSV",
            sens.to_csv(index=False).encode("utf-8"),
            "sensitivity_results.csv",
            "text/csv",
            use_container_width=True,
        )

    st.markdown("**Data preview**")
    st.dataframe(trips_df.head(30), use_container_width=True, hide_index=True)

    panel_close()

with tab5:
    left, right = st.columns([1.08, 0.92])
    with left:
        panel_open()
        st.subheader("Mathematical model")
        st.latex(r"T_r = 60\frac{d_r}{v_r}+\frac{m}{60}\left(\sum_{i=1}^{n_{s,r}}S_i+\sum_{j=1}^{n_{l,r}}L_j\right)")
        st.markdown(
            "**T** = total trip time (min), **d** = route length (km), **v** = route speed (km/h), **m** = delay multiplier, "
            "and **S** and **L** are sampled stop-sign and traffic-signal delays in seconds."
        )
        st.markdown(
            "**Basic model:** travel time = route distance / constant driving speed. "
            "**Added stochastic component:** sampled waiting times at stop signs and traffic lights. "
            "This relaxes the assumption of no intersection delay. The delay multiplier lets us test parameter sensitivity."
        )
        st.markdown(
            "**Assumptions:** fixed driving speed, independent intersection waits, and no interactions between simulated vehicles. "
            "The moving cars in the banner are a visual illustration, not modeled vehicle trajectories."
        )
        panel_close()
    with right:
        panel_open()
        st.subheader("Verification and validation")
        st.markdown("**Verification**")
        st.markdown("- deterministic time is computed correctly")
        st.markdown("- zero-delay cases behave as expected")
        st.markdown("- seeded runs are reproducible")
        st.markdown("- sampled delays remain nonnegative")
        st.markdown("- experiment exports and delay distributions are tested")
        st.markdown("**Validation status**")
        st.markdown(
            "The current default values are illustrative. For stronger validation, collect observed delays at stop signs and traffic lights, document route distance and free-flow speed, and compare observed trip times with the model outputs."
        )
        panel_close()

    st.markdown('<div class="footer-line">TrafficLab · pixel dashboard edition · classroom simulation model</div>', unsafe_allow_html=True)

